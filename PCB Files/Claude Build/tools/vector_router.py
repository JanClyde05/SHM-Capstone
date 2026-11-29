# Grid router for the "Claude Build" boards. Runs INSIDE Vector's kicad_script tool (file mode): it uses the
# names that tool provides (kicad, text). Not a standalone program, and not a general autorouter: it was written
# for these two boards and every result is judged by BoardFile.check() and then by KiCad's own DRC.
#
# How it works
#   * A lattice of points every step/2 mm covers the board. For every copper layer it keeps, at each point, the
#     distance to the nearest copper and to the nearest copper of a second net, so "how far is foreign copper
#     from here" is one array lookup for any net.
#   * Nodes are the points every `step` mm. A move between neighbouring nodes (straight or 45 degrees) is allowed
#     when the track's half width plus the clearance fits at both nodes and at the point between them.
#   * scipy's Dijkstra finds the cheapest way over all routable layers (vias have a price), from the copper a net
#     already has to the nearest pad that is not joined yet.
#   * A pad is left by a short piece along one axis and then at 45 degrees to a node; that piece is measured with
#     BoardFile.room(), which knows the exact rules.
#   * Laid copper is checked with BoardFile.check(); a way that breaks a rule is taken back and searched again
#     with the place of the fault closed.
#   * With soft=True a net may cross other routed nets at a price: those are then taken up and laid again.

import math
import time

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

REACH = 1.8          # mm: copper further away than this does not matter to a track or via
SQRT2 = math.sqrt(2.0)
EPS = 0.006          # mm kept in hand against rounding


class Router:
    def __init__(self, board, base_path, *, step=0.325, route_layers=("F.Cu", "In2.Cu", "B.Cu"), screw_radius=3.2,
                 screw_layers=("F.Cu", "B.Cu"), protected=(), via_pad_gap=0.1, widths=None, layer_cost=None,
                 via_cost=None, soft_cost=6.0, hand_ids=(), seeds=None, plane_nets=("GND",)):
        self.board = board
        self.base = kicad.BoardFile.load(base_path)
        self.step = step
        self.h = step / 2.0
        x1, y1, x2, y2 = board.bounds()
        self.x0 = math.floor(x1 / step) * step
        self.y0 = math.floor(y1 / step) * step
        self.nx = int(math.ceil((x2 - self.x0) / step)) + 1
        self.ny = int(math.ceil((y2 - self.y0) / step)) + 1
        self.nxf = 2 * self.nx - 1
        self.nyf = 2 * self.ny - 1
        self.xs = (self.x0 + np.arange(self.nxf) * self.h).astype(np.float64)
        self.ys = (self.y0 + np.arange(self.nyf) * self.h).astype(np.float64)
        self.all_layers = list(board.layers())
        self.route_layers = [layer for layer in route_layers if layer in self.all_layers]
        self.protected = set(protected)
        self.hand_ids = set(hand_ids)          # pieces laid by hand: never taken up, never crossed
        self.seeds = dict(seeds or {})         # net -> pads that hand-laid copper already joins
        self.hand = {}
        self.plane_nets = set(plane_nets)      # nets a zone will carry: each pad only needs a via into it
        self.via_pad_gap = via_pad_gap
        self.widths = dict(widths or {})
        self.layer_cost = layer_cost or {}
        self.via_cost = via_cost or {}
        self.soft_cost = soft_cost
        self._rules = {}
        self._nid = {}
        self.items = {}
        self.forbid = {}
        self.history = {layer: np.zeros((self.ny, self.nx), np.float32) for layer in self.route_layers}
        self.penalty = {layer: {} for layer in self.route_layers}
        self.log = []
        self.clearances = sorted({self.rules(net)["clearance"] for net in board.nets()} | {self.rules("")["clearance"]})
        self.fields = {"hard": self._new_fields(), "full": None}
        self.block = {layer: np.zeros((self.nyf, self.nxf), bool) for layer in self.all_layers}
        self.via_block = np.zeros((self.ny, self.nx), bool)
        self._static(screw_radius, screw_layers)
        for pad in board.pads():
            layers = self.all_layers if pad["throughHole"] else [layer for layer in pad["layers"] if layer in self.all_layers]
            x1, y1, x2, y2 = pad["boxMm"]
            if pad["shape"] == "circle":
                item = self._item("circle", ((x1 + x2) / 2, (y1 + y2) / 2, (x2 - x1) / 2), layers, pad["net"])
            else:
                item = self._item("rect", (x1, y1, x2, y2), layers, pad["net"])
            self._apply(self.fields["hard"], item)
        routed = [piece for piece in board.copper() if piece["kind"] != "pad"]
        for piece in routed:
            if piece["net"] in self.protected or piece["id"] in self.hand_ids:
                item = self._piece_item(piece, ("hand", piece["net"]))
                self.hand[piece["id"]] = item
                self._apply(self.fields["hard"], item)
                if piece["kind"] == "via":
                    self._hole(self.hole_hard, piece["at"], piece["drillMm"] / 2)
        self.fields["full"] = {layer: {c: [array.copy() for array in triple] for c, triple in by_c.items()}
                               for layer, by_c in self.fields["hard"].items()}
        self.hole_full = self.hole_hard.copy()
        for piece in routed:
            if piece["net"] not in self.protected and piece["id"] not in self.hand_ids:
                self._register(piece, piece["net"])
        for plane_net in self.plane_nets:
            self._group_plane(plane_net)

    # ------------------------------------------------------------------ rules, ids, lattice
    def rules(self, net):
        if net not in self._rules:
            self._rules[net] = self.board.rules(net)
        return self._rules[net]

    def nid(self, net):
        if net not in self._nid:
            self._nid[net] = len(self._nid) + 1
        return self._nid[net]

    def width(self, net):
        return self.widths.get(net, self.rules(net)["track_width"])

    def node_xy(self, iy, ix):
        return round(self.x0 + ix * self.step, 4), round(self.y0 + iy * self.step, 4)

    def node_of(self, x, y):
        return int(round((y - self.y0) / self.step)), int(round((x - self.x0) / self.step))

    def _new_fields(self):
        shape = (self.nyf, self.nxf)
        return {layer: {c: [np.full(shape, REACH, np.float32), np.zeros(shape, np.int32), np.full(shape, REACH, np.float32)]
                        for c in self.clearances} for layer in self.all_layers}

    def _window(self, bbox, reach=REACH, clip=None):
        ix0 = max(int(math.floor((bbox[0] - reach - self.x0) / self.h)), 0)
        iy0 = max(int(math.floor((bbox[1] - reach - self.y0) / self.h)), 0)
        ix1 = min(int(math.ceil((bbox[2] + reach - self.x0) / self.h)) + 1, self.nxf)
        iy1 = min(int(math.ceil((bbox[3] + reach - self.y0) / self.h)) + 1, self.nyf)
        if clip:
            iy0, iy1, ix0, ix1 = max(iy0, clip[0]), min(iy1, clip[1]), max(ix0, clip[2]), min(ix1, clip[3])
        return iy0, iy1, ix0, ix1

    # ------------------------------------------------------------------ obstacles
    def _item(self, kind, geom, layers, net, owner=None, key=None):
        if kind == "rect":
            bbox = tuple(geom)
        elif kind == "circle":
            bbox = (geom[0] - geom[2], geom[1] - geom[2], geom[0] + geom[2], geom[1] + geom[2])
        else:
            half = geom[4] / 2
            bbox = (min(geom[0], geom[2]) - half, min(geom[1], geom[3]) - half, max(geom[0], geom[2]) + half, max(geom[1], geom[3]) + half)
        return {"kind": kind, "geom": tuple(geom), "layers": list(layers), "net": net, "nid": self.nid(net),
                "c": self.rules(net)["clearance"], "bbox": bbox, "owner": owner, "key": key}

    def _piece_item(self, piece, owner):
        if piece["kind"] == "via":
            x, y = piece["at"]
            return self._item("circle", (x, y, piece["diameterMm"] / 2), self.all_layers, piece["net"], owner, piece["id"])
        (ax, ay), (bx, by) = piece["start"], piece["end"]
        return self._item("seg", (ax, ay, bx, by, piece["widthMm"]), [piece["layer"]], piece["net"], owner, piece["id"])

    @staticmethod
    def _distance(item, X, Y):
        kind, g = item["kind"], item["geom"]
        if kind == "rect":
            dx = np.maximum(np.maximum(g[0] - X, X - g[2]), 0.0)
            dy = np.maximum(np.maximum(g[1] - Y, Y - g[3]), 0.0)
            return np.hypot(dx, dy)
        if kind == "circle":
            return np.maximum(np.hypot(X - g[0], Y - g[1]) - g[2], 0.0)
        ax, ay, bx, by, width = g
        vx, vy = bx - ax, by - ay
        length2 = vx * vx + vy * vy
        if length2 < 1e-12:
            return np.maximum(np.hypot(X - ax, Y - ay) - width / 2, 0.0)
        t = np.clip(((X - ax) * vx + (Y - ay) * vy) / length2, 0.0, 1.0)
        return np.maximum(np.hypot(X - (ax + t * vx), Y - (ay + t * vy)) - width / 2, 0.0)

    def _apply(self, fields, item, clip=None):
        iy0, iy1, ix0, ix1 = self._window(item["bbox"], clip=clip)
        if iy0 >= iy1 or ix0 >= ix1:
            return
        distance = self._distance(item, self.xs[None, ix0:ix1], self.ys[iy0:iy1, None]).astype(np.float32)
        if distance.shape != (iy1 - iy0, ix1 - ix0):
            distance = np.broadcast_to(distance, (iy1 - iy0, ix1 - ix0)).copy()
        for layer in item["layers"]:
            for c in self.clearances:
                d1, n1, d2 = fields[layer][c]
                d = distance - max(0.0, item["c"] - c)
                D1, N1, D2 = d1[iy0:iy1, ix0:ix1], n1[iy0:iy1, ix0:ix1], d2[iy0:iy1, ix0:ix1]
                same = N1 == item["nid"]
                closer = d < D1
                other_closer = closer & ~same
                other_far = ~closer & ~same
                np.minimum(D1, d, out=D1, where=same)
                D2[other_closer] = D1[other_closer]
                D1[other_closer] = d[other_closer]
                N1[other_closer] = item["nid"]
                np.minimum(D2, d, out=D2, where=other_far)

    def _hole(self, array, at, radius, clip=None):
        bbox = (at[0] - radius, at[1] - radius, at[0] + radius, at[1] + radius)
        iy0, iy1, ix0, ix1 = self._window(bbox, clip=clip)
        if iy0 >= iy1 or ix0 >= ix1:
            return
        d = np.maximum(np.hypot(self.xs[None, ix0:ix1] - at[0], self.ys[iy0:iy1, None] - at[1]) - radius, 0.0)
        np.minimum(array[iy0:iy1, ix0:ix1], d.astype(np.float32), out=array[iy0:iy1, ix0:ix1])

    def _static(self, screw_radius, screw_layers):
        shape = (self.nyf, self.nxf)
        default = self.rules("")
        inside = np.zeros(shape, bool)
        edge_d = np.full(shape, REACH, np.float32)
        for (ax, ay), (bx, by) in self.board.edge():
            if ay != by:
                rows = (self.ys >= min(ay, by)) & (self.ys < max(ay, by))
                if rows.any():
                    crossing = ax + (self.ys[rows] - ay) * (bx - ax) / (by - ay)
                    inside[rows, :] ^= self.xs[None, :] < crossing[:, None]
            item = {"kind": "seg", "geom": (ax, ay, bx, by, 0.0)}
            iy0, iy1, ix0, ix1 = self._window((min(ax, bx), min(ay, by), max(ax, bx), max(ay, by)))
            d = self._distance(item, self.xs[None, ix0:ix1], self.ys[iy0:iy1, None]).astype(np.float32)
            np.minimum(edge_d[iy0:iy1, ix0:ix1], d, out=edge_d[iy0:iy1, ix0:ix1])
        self.inside = inside
        self.edge_room = np.where(inside, edge_d - default["edge_clearance"], -9.0).astype(np.float32)
        npth = np.full(shape, REACH, np.float32)
        self.hole_hard = np.full(shape, REACH, np.float32)
        for hole in self.board.holes():
            self._hole(npth, hole["at"], hole["diameterMm"] / 2)
            self._hole(self.hole_hard, hole["at"], hole["diameterMm"] / 2)
        self.static_room = np.minimum(self.edge_room, npth - default["hole_clearance"])
        smd = np.full(shape, REACH, np.float32)
        for pad in self.board.pads():
            item = {"kind": "rect", "geom": tuple(pad["boxMm"])}
            iy0, iy1, ix0, ix1 = self._window(pad["boxMm"])
            d = self._distance(item, self.xs[None, ix0:ix1], self.ys[iy0:iy1, None]).astype(np.float32)
            target = self.hole_hard if pad["throughHole"] else smd
            np.minimum(target[iy0:iy1, ix0:ix1], d, out=target[iy0:iy1, ix0:ix1])
        self.smd_d = smd
        self.via_in_pad = np.zeros((self.ny, self.nx), bool)      # nodes where a via may sit on a pad (set by hand)
        for number, hole in enumerate(self.board.holes()):
            if hole["diameterMm"] >= 2.0 and screw_radius:
                item = self._item("circle", (hole["at"][0], hole["at"][1], screw_radius), list(screw_layers), f"screw-head-{number}")
                item["c"] = 0.0
                self._apply(self.fields["hard"], item)

    def close(self, box, layers=(), vias=True):
        """No tracks of the router on `layers` inside `box` (x1, y1, x2, y2), and no vias when `vias`."""
        iy0, iy1, ix0, ix1 = self._window(box, reach=0.0)
        for layer in layers:
            self.block[layer][iy0:iy1, ix0:ix1] = True
        if vias:
            self.via_block[(iy0 + 1) // 2:(iy1 + 1) // 2, (ix0 + 1) // 2:(ix1 + 1) // 2] = True

    # ------------------------------------------------------------------ registry of routed copper
    def _register(self, piece, owner):
        item = self._piece_item(piece, owner)
        self.items[piece["id"]] = item
        self._apply(self.fields["full"], item)
        if piece["kind"] == "via":
            item["drill"] = piece["drillMm"]
            self._hole(self.hole_full, piece["at"], piece["drillMm"] / 2)
        return item

    def register_laid(self, mark, owner):
        return [self._register(piece, owner) for piece in self.board.laid(mark)]

    def _group_plane(self, net):
        """After a load every routed piece is owned by its net; a plane net's pieces are grouped by what touches."""
        ground = [item for item in self.items.values() if item["net"] == net]
        parent = {}

        def find(a):
            while parent.setdefault(a, a) != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a

        for item in ground:
            g = item["geom"]
            ends = [(round(g[0], 3), round(g[1], 3))] if item["kind"] == "circle" else [(round(g[0], 3), round(g[1], 3)), (round(g[2], 3), round(g[3], 3))]
            for end in ends:
                parent[find(("item", item["key"]))] = find(("at", end))
        for item in ground:
            item["owner"] = (net, str(find(("item", item["key"]))))

    def owners(self, net):
        return {item["owner"] for item in self.items.values() if item["net"] == net}

    def rip(self, owner):
        keys = [key for key, item in self.items.items() if item["owner"] == owner]
        if not keys:
            return 0
        boxes = [self.items[key]["bbox"] for key in keys]
        self.board.take_up(keys)
        for key in keys:
            del self.items[key]
        bbox = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
        self.rebuild(bbox)
        return len(keys)

    def rebuild(self, bbox):
        clip = self._window(bbox)
        iy0, iy1, ix0, ix1 = clip
        for layer in self.all_layers:
            for c in self.clearances:
                for k in range(3):
                    self.fields["full"][layer][c][k][iy0:iy1, ix0:ix1] = self.fields["hard"][layer][c][k][iy0:iy1, ix0:ix1]
        self.hole_full[iy0:iy1, ix0:ix1] = self.hole_hard[iy0:iy1, ix0:ix1]
        reach = (bbox[0] - 2 * REACH, bbox[1] - 2 * REACH, bbox[2] + 2 * REACH, bbox[3] + 2 * REACH)
        for item in self.items.values():
            b = item["bbox"]
            if b[2] < reach[0] or b[0] > reach[2] or b[3] < reach[1] or b[1] > reach[3]:
                continue
            self._apply(self.fields["full"], item, clip=clip)
            if item["kind"] == "circle":
                self._hole(self.hole_full, item["geom"][:2], item.get("drill", 0.3) / 2, clip=clip)

    # ------------------------------------------------------------------ maps and graph for one net
    def maps(self, net, width, window, soft=False, layers=None):
        iy0, iy1, ix0, ix1 = window
        fy, fx = slice(2 * iy0, 2 * iy1 - 1), slice(2 * ix0, 2 * ix1 - 1)
        rules = self.rules(net)
        c, nid = rules["clearance"], self.nid(net)
        reach = width / 2 + c
        m_orth = math.sqrt(reach ** 2 + (self.h / 2) ** 2) - reach + EPS
        m_diag = math.sqrt(reach ** 2 + (self.h * SQRT2 / 2) ** 2) - reach + EPS
        closed = np.zeros((iy1 - iy0, ix1 - ix0), bool)
        for x, y, radius in self.forbid.get(net, ()):
            gy = self.y0 + np.arange(iy0, iy1) * self.step
            gx = self.x0 + np.arange(ix0, ix1) * self.step
            closed |= np.hypot(gx[None, :] - x, gy[:, None] - y) <= radius
        result = {"window": window, "width": width, "net": net, "layers": {}, "soft": soft}
        for layer in (layers or self.route_layers):
            entry = {}
            for which in (("full", "hard") if soft else ("full",)):
                d1, n1, d2 = self.fields[which][layer][c]
                slack = np.where(n1[fy, fx] == nid, d2[fy, fx], d1[fy, fx]) - c
                slack = np.minimum(slack, self.static_room[fy, fx]) - width / 2
                slack = np.where(self.block[layer][fy, fx], -9.0, slack)
                node = (slack[::2, ::2] >= m_orth) & ~closed
                node_d = (slack[::2, ::2] >= m_diag) & ~closed
                mid_d = slack[1::2, 1::2] >= m_diag
                entry[which] = {
                    "node": node,
                    "E": node[:, :-1] & node[:, 1:] & (slack[::2, 1::2] >= m_orth),
                    "S": node[:-1, :] & node[1:, :] & (slack[1::2, ::2] >= m_orth),
                    "SE": node_d[:-1, :-1] & node_d[1:, 1:] & mid_d,
                    "NE": node_d[1:, :-1] & node_d[:-1, 1:] & mid_d,
                }
            result["layers"][layer] = entry
        via_r = rules["via_diameter"] / 2
        cy, cx = slice(2 * iy0, 2 * iy1 - 1, 2), slice(2 * ix0, 2 * ix1 - 1, 2)
        for which in (("full", "hard") if soft else ("full",)):
            ok = ~closed
            for layer in self.all_layers:
                d1, n1, d2 = self.fields[which][layer][c]
                ok &= (np.where(n1[cy, cx] == nid, d2[cy, cx], d1[cy, cx]) - c) >= via_r + EPS
            ok &= self.static_room[cy, cx] >= via_r + EPS
            hole = self.hole_full if which == "full" else self.hole_hard
            ok &= hole[cy, cx] >= rules["via_drill"] / 2 + rules["hole_to_hole"] + EPS
            ok &= (self.smd_d[cy, cx] >= via_r + self.via_pad_gap) | self.via_in_pad[iy0:iy1, ix0:ix1]
            ok &= ~self.via_block[iy0:iy1, ix0:ix1]
            result["via_" + which] = ok
        return result

    def graph(self, maps, sources, *, vias=True):
        """A sparse graph over the window's nodes on every layer of `maps`, plus one extra node joined to `sources`."""
        iy0, iy1, ix0, ix1 = maps["window"]
        ny, nx = iy1 - iy0, ix1 - ix0
        per_layer = ny * nx
        layers = list(maps["layers"])
        total = per_layer * len(layers) + 1
        index = np.arange(per_layer).reshape(ny, nx)
        soft = maps["soft"]
        which = "hard" if soft else "full"
        net_class = self.rules(maps["net"])["net_class"]
        costs = self.layer_cost.get(maps["net"], self.layer_cost.get(net_class, {}))
        rows, cols, weights = [], [], []
        pairs = {"E": (index[:, :-1], index[:, 1:], self.step), "S": (index[:-1, :], index[1:, :], self.step),
                 "SE": (index[:-1, :-1], index[1:, 1:], self.step * SQRT2), "NE": (index[1:, :-1], index[:-1, 1:], self.step * SQRT2)}
        for li, layer in enumerate(layers):
            entry = maps["layers"][layer]
            factor = costs.get(layer, 1.0)
            penalty = self.penalty.get(layer, {}).get(net_class)
            node_cost = np.ones(per_layer, np.float32) if penalty is None else penalty[iy0:iy1, ix0:ix1].ravel()
            history = self.history[layer][iy0:iy1, ix0:ix1].ravel() if layer in self.history else None
            for name, (a, b, length) in pairs.items():
                allowed = entry[which][name]
                A, B = a[allowed], b[allowed]
                weight = length * factor * 0.5 * (node_cost[A] + node_cost[B])
                if soft:
                    crossing = ~entry["full"][name][allowed]
                    weight = weight + crossing * (self.soft_cost + history[A] + history[B])
                rows.append(A + li * per_layer)
                cols.append(B + li * per_layer)
                weights.append(weight.astype(np.float64))
        if vias and len(layers) > 1:
            price = self.via_cost.get(maps["net"], self.via_cost.get(net_class, 3.0))
            via_ok = maps["via_" + which]
            for la in range(len(layers)):
                for lb in range(la + 1, len(layers)):
                    allowed = via_ok & maps["layers"][layers[la]][which]["node"] & maps["layers"][layers[lb]][which]["node"]
                    A = index[allowed]
                    weight = np.full(A.size, price, np.float64)
                    if soft:
                        clean = maps["via_full"] & maps["layers"][layers[la]]["full"]["node"] & maps["layers"][layers[lb]]["full"]["node"]
                        weight = weight + (~clean[allowed]) * 2 * self.soft_cost
                    rows.append(A + la * per_layer)
                    cols.append(A + lb * per_layer)
                    weights.append(weight)
        if sources:
            nodes = np.fromiter(sources.keys(), np.int64)
            rows.append(np.full(nodes.size, total - 1, np.int64))
            cols.append(nodes)
            weights.append(np.maximum(np.fromiter((sources[int(node)] for node in nodes), np.float64), 1e-6))
        rows, cols, weights = np.concatenate(rows), np.concatenate(cols), np.concatenate(weights)
        matrix = coo_matrix((np.concatenate([weights, weights]), (np.concatenate([rows, cols]), np.concatenate([cols, rows]))),
                            shape=(total, total)).tocsr()
        return matrix, per_layer, layers

    # ------------------------------------------------------------------ leaving a pad
    def access(self, pad, net, width, layer, window, *, soft=False, spread=0.7, keep=10):
        """Ways from a pad's centre to nodes beside it on `layer`: a piece along one axis, then one at 45 degrees."""
        px, py = pad["at"]
        x1, y1, x2, y2 = pad["boxMm"]
        minor = min(x2 - x1, y2 - y1)
        stub_width = min(width, max(self.rules(net)["min_track_width"], 0.2, minor)) if pad["shape"] != "circle" else width
        iy0, iy1, ix0, ix1 = window
        gx0 = max(int(math.ceil((x1 - spread - self.x0) / self.step)), ix0)
        gx1 = min(int(math.floor((x2 + spread - self.x0) / self.step)), ix1 - 1)
        gy0 = max(int(math.ceil((y1 - spread - self.y0) / self.step)), iy0)
        gy1 = min(int(math.floor((y2 + spread - self.y0) / self.step)), iy1 - 1)
        ways, sample_x, sample_y, owner = [], [], [], []
        wide_x = (x2 - x1) >= (y2 - y1)
        for iy in range(gy0, gy1 + 1):
            for ix in range(gx0, gx1 + 1):
                nx_, ny_ = self.node_xy(iy, ix)
                dx, dy = nx_ - px, ny_ - py
                options = []
                if abs(dx) < 1e-4 and abs(dy) < 1e-4:
                    options.append(([(px, py)], 0.0))
                elif abs(dx) < 1e-4 or abs(dy) < 1e-4:
                    along_long = (abs(dy) < 1e-4) == wide_x
                    options.append(([(px, py), (nx_, ny_)], 0.0 if along_long else 0.1))
                elif abs(abs(dx) - abs(dy)) < 1e-4:
                    options.append(([(px, py), (nx_, ny_)], 0.15))
                elif abs(dx) > abs(dy):
                    options.append(([(px, py), (round(nx_ - math.copysign(abs(dy), dx), 4), py), (nx_, ny_)], 0.1 if wide_x else 0.3))
                    options.append(([(px, py), (round(px + math.copysign(abs(dy), dx), 4), ny_), (nx_, ny_)], 0.35))
                else:
                    options.append(([(px, py), (px, round(ny_ - math.copysign(abs(dx), dy), 4)), (nx_, ny_)], 0.3 if wide_x else 0.1))
                    options.append(([(px, py), (nx_, round(py + math.copysign(abs(dx), dy), 4)), (nx_, ny_)], 0.35))
                for points, extra in options:
                    length = sum(math.dist(a, b) for a, b in zip(points, points[1:]))
                    number = len(ways)
                    ways.append({"node": (iy, ix), "points": points, "cost": length + extra, "width": stub_width, "layer": layer})
                    if len(points) == 1:
                        sample_x.append(px)
                        sample_y.append(py)
                        owner.append(number)
                    for a, b in zip(points, points[1:]):
                        count = max(int(math.ceil(math.dist(a, b) / 0.07)), 1)
                        for k in range(count + 1):
                            sample_x.append(a[0] + (b[0] - a[0]) * k / count)
                            sample_y.append(a[1] + (b[1] - a[1]) * k / count)
                            owner.append(number)
        if not ways:
            return []
        X, Y, owner = np.array(sample_x), np.array(sample_y), np.array(owner)
        need = stub_width / 2 + 0.004
        worst = np.full(len(ways), 9.0)
        np.minimum.at(worst, owner, np.asarray(self.board.room(X, Y, layer, net)))
        good = worst >= need
        if soft:
            worst_base = np.full(len(ways), 9.0)
            np.minimum.at(worst_base, owner, np.asarray(self.base.room(X, Y, layer, net)))
            for number in np.nonzero(~good & (worst_base >= need))[0]:
                ways[number]["cost"] += 2 * self.soft_cost
                ways[number]["soft"] = True
                good[number] = True
        chosen = sorted((ways[number] for number in np.nonzero(good)[0]), key=lambda way: way["cost"])
        best = {}
        for way in chosen:
            best.setdefault(way["node"], way)
        return list(best.values())[:keep]

    # ------------------------------------------------------------------ paths
    def _moves_ok(self, entry, a, b):
        """Whether the two-piece way from node a to node b (45 degrees then straight, or the other order) is open."""
        (ay, ax), (by, bx) = a, b
        dy, dx = by - ay, bx - ax
        sy, sx = (dy > 0) - (dy < 0), (dx > 0) - (dx < 0)
        diagonal = min(abs(dy), abs(dx))
        straight = max(abs(dy), abs(dx)) - diagonal
        straight_step = (sy, 0) if abs(dy) > abs(dx) else (0, sx)
        for order in ("diagonal-first", "straight-first"):
            steps = [(sy, sx)] * diagonal + [straight_step] * straight if order == "diagonal-first" else [straight_step] * straight + [(sy, sx)] * diagonal
            y, x, ok, nodes = ay, ax, True, [(ay, ax)]
            for my, mx in steps:
                ny_, nx_ = y + my, x + mx
                if my and mx:
                    name = "SE" if my == mx else "NE"
                    ok = entry[name][min(y, ny_), min(x, nx_)]
                elif mx:
                    ok = entry["E"][y, min(x, nx_)]
                else:
                    ok = entry["S"][min(y, ny_), x]
                if not ok:
                    break
                y, x = ny_, nx_
                nodes.append((y, x))
            if ok:
                return nodes
        return None

    def smooth(self, maps, layer, nodes):
        """Fewer bends: from each point, the furthest later bend that a clean two-piece way reaches."""
        if len(nodes) < 3:
            return nodes
        entry = maps["layers"][layer]["full"]
        bends = [0]
        for k in range(1, len(nodes) - 1):
            before = (nodes[k][0] - nodes[k - 1][0], nodes[k][1] - nodes[k - 1][1])
            after = (nodes[k + 1][0] - nodes[k][0], nodes[k + 1][1] - nodes[k][1])
            if before != after:
                bends.append(k)
        bends.append(len(nodes) - 1)
        out, position = [nodes[0]], 0
        while position < len(nodes) - 1:
            done = False
            for target in reversed([k for k in bends if k > position + 1][-14:]):
                way = self._moves_ok(entry, nodes[position], nodes[target])
                if way:
                    out.extend(way[1:])
                    position = target
                    done = True
                    break
            if not done:
                position += 1
                out.append(nodes[position])
        return out

    def _polyline(self, window, nodes):
        iy0, _, ix0, _ = window
        points = [self.node_xy(iy + iy0, ix + ix0) for iy, ix in nodes]
        out = [points[0]]
        for k in range(1, len(points)):
            if k + 1 < len(points):
                a, b, c = out[-1], points[k], points[k + 1]
                if abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) < 1e-7:
                    continue
            out.append(points[k])
        return out

    def _ensure_vertex(self, net, layer, at):
        for piece in self.board.copper_at(at[0], at[1], layer):
            if piece["kind"] != "segment" or piece["net"] != net:
                continue
            if math.dist(piece["start"], at) < 1e-3 or math.dist(piece["end"], at) < 1e-3:
                continue
            (ax, ay), (bx, by) = piece["start"], piece["end"]
            if abs((bx - ax) * (at[1] - ay) - (by - ay) * (at[0] - ax)) > 1e-3 * max(math.dist((ax, ay), (bx, by)), 1e-6):
                continue
            old = self.items.pop(piece["id"], None)
            halves = self.board.split(piece, at)
            if old is not None:
                for half in halves:
                    item = self._piece_item(half, old["owner"])
                    self.items[half["id"]] = item
            return True
        return False

    # ------------------------------------------------------------------ one net
    def net_window(self, pads, margin):
        xs = [v for pad in pads for v in (pad["boxMm"][0], pad["boxMm"][2])]
        ys = [v for pad in pads for v in (pad["boxMm"][1], pad["boxMm"][3])]
        ix0 = max(int(math.floor((min(xs) - margin - self.x0) / self.step)), 0)
        ix1 = min(int(math.ceil((max(xs) + margin - self.x0) / self.step)) + 1, self.nx)
        iy0 = max(int(math.floor((min(ys) - margin - self.y0) / self.step)), 0)
        iy1 = min(int(math.ceil((max(ys) + margin - self.y0) / self.step)) + 1, self.ny)
        return iy0, iy1, ix0, ix1

    def route_net(self, net, *, soft=False, margin=5.0, width=None, tries=3, owner=None, deadline=None):
        """Joins every pad of a net that has no copper yet. Returns what was joined, what is missing and who was taken up."""
        pads = self.board.pads(net)
        report = {"net": net, "pads": len(pads), "joined": 0, "missing": [], "ripped": [], "width": None}
        if len(pads) < 2:
            return report
        width = width or self.width(net)
        report["width"] = width
        owner = owner or net
        window = self.net_window(pads, margin)
        iy0, iy1, ix0, ix1 = window
        nx = ix1 - ix0
        seeded = [k for k in range(len(pads)) if pads[k]["pad"] in self.seeds.get(net, ())]
        middle = [pads[k] for k in seeded] or pads
        centre = (sum(pad["at"][0] for pad in middle) / len(middle), sum(pad["at"][1] for pad in middle) / len(middle))
        order = sorted((k for k in range(len(pads)) if k not in seeded), key=lambda k: math.dist(pads[k]["at"], centre))
        joined, waiting = (seeded, order) if seeded else ([order[0]], order[1:])
        tree = set()                                  # (layer, iy, ix) in board node indices
        attempt = 0
        ways = {}                                     # pad index -> ways out of it; kept until something near changes
        while waiting:
            if deadline and time.time() > deadline:
                report["missing"] = [pads[m]["pad"] for m in waiting]
                report["why"] = "out of time"
                break
            maps = self.maps(net, width, window, soft=soft)
            layers = list(maps["layers"])
            per_layer = (iy1 - iy0) * nx

            def number(layer, iy, ix):
                return layers.index(layer) * per_layer + (iy - iy0) * nx + (ix - ix0)

            sources, source_way = {}, {}
            for k in joined + waiting:
                if k in ways:
                    continue
                pad_layers = layers if pads[k]["throughHole"] else [layer for layer in pads[k]["layers"] if layer in layers]
                ways[k] = [way for layer in pad_layers for way in self.access(pads[k], net, width, layer, window, soft=soft)]
            for k in joined:
                for way in ways[k]:
                    node = number(way["layer"], *way["node"])
                    if node not in sources or way["cost"] < sources[node]:
                        sources[node] = way["cost"]
                        source_way[node] = way
            for layer, iy, ix in tree:
                if layer in layers and iy0 <= iy < iy1 and ix0 <= ix < ix1:
                    node = number(layer, iy, ix)
                    sources[node] = 0.0
                    source_way.pop(node, None)
            if not sources:
                report["missing"] = [pads[k]["pad"] for k in joined + waiting]
                report["why"] = "no way out of " + pads[joined[0]]["pad"]
                return report
            matrix, _, _ = self.graph(maps, sources)
            start = matrix.shape[0] - 1
            distance, previous = dijkstra(matrix, directed=True, indices=start, return_predecessors=True)
            best = None
            for k in waiting:
                for way in ways[k]:
                    node = number(way["layer"], *way["node"])
                    cost = distance[node] + way["cost"]
                    if np.isfinite(cost) and (best is None or cost < best[0]):
                        best = (cost, k, way, node)
            if best is None:
                if margin < 60:
                    margin = 80.0
                    window = self.net_window(pads, margin)
                    iy0, iy1, ix0, ix1 = window
                    nx = ix1 - ix0
                    ways.clear()
                    continue
                report["missing"] = [pads[k]["pad"] for k in waiting]
                report["why"] = "no way found"
                break
            _, k, end_way, node = best
            chain = [node]
            while previous[chain[-1]] != start and previous[chain[-1]] >= 0:
                chain.append(int(previous[chain[-1]]))
            chain.reverse()
            first = chain[0]
            runs = []
            for node in chain:
                layer = layers[node // per_layer]
                iy, ix = divmod(node % per_layer, nx)
                if runs and runs[-1][0] == layer:
                    runs[-1][1].append((iy, ix))
                else:
                    runs.append((layer, [(iy, ix)]))
            mark = self.board.mark()
            start_way = source_way.get(first)
            new_nodes, joins = [], []
            if start_way is None:
                joins.append((runs[0][0], self.node_xy(runs[0][1][0][0] + iy0, runs[0][1][0][1] + ix0)))
            for at_layer, at_xy in joins:
                self._ensure_vertex(net, at_layer, at_xy)
            mark = self.board.mark()
            if start_way is not None and len(start_way["points"]) > 1:
                self.board.add_track(net, start_way["points"], start_way["layer"], width=start_way["width"])
            for position, (layer, nodes) in enumerate(runs):
                nodes = self.smooth(maps, layer, nodes)
                new_nodes += [(layer, iy + iy0, ix + ix0) for iy, ix in nodes]
                line = self._polyline(window, nodes)
                if len(line) > 1:
                    self.board.add_track(net, line, layer, width=width)
                if position:
                    via_at = self.node_xy(nodes[0][0] + iy0, nodes[0][1] + ix0)
                    if not any(piece["kind"] == "via" and piece["net"] == net for piece in self.board.copper_at(via_at[0], via_at[1])):
                        self.board.add_via(net, via_at)
                    new_nodes += [(other, nodes[0][0] + iy0, nodes[0][1] + ix0) for other in layers]
            if len(end_way["points"]) > 1:
                self.board.add_track(net, list(reversed(end_way["points"])), end_way["layer"], width=end_way["width"])
            problems = self.board.check([net])
            if problems and soft:
                victims = self._victims(problems, net)
                if victims is not None:
                    for victim in victims:
                        report["ripped"].append(victim)
                        self._history(problems)
                        self.rip(victim)
                    ways.clear()
                    problems = self.board.check([net])
            if problems:
                self.board.undo(mark)
                attempt += 1
                ways.clear()
                for problem in problems[:6]:
                    self.forbid.setdefault(net, []).append((problem["at"][0], problem["at"][1], 0.45))
                self.log.append({"net": net, "to": pads[k]["pad"], "problems": problems[:3]})
                if attempt >= tries:
                    report["missing"] = [pads[m]["pad"] for m in waiting]
                    report["why"] = "check: " + "; ".join(f'{p["kind"]} vs {p.get("other")}' for p in problems[:3])
                    break
                continue
            attempt = 0
            self.register_laid(mark, owner)
            tree.update(new_nodes)
            joined.append(k)
            waiting.remove(k)
            report["joined"] += 1
        return report

    def _victims(self, problems, net):
        owners = set()
        for problem in problems:
            other = str(problem.get("other", ""))
            if other.startswith("a via of "):
                other = other[len("a via of "):]
            if problem["kind"] not in ("clearance", "hole_clearance", "hole_to_hole", "shorting_items", "tracks_crossing"):
                return None
            if other == net or other in self.protected:
                return None
            candidates = [item for item in self.items.values() if item["net"] == other]
            if not candidates:
                return None
            if other in self.plane_nets:
                at = problem["at"]
                nearest = min(candidates, key=lambda item: max(item["bbox"][0] - at[0], at[0] - item["bbox"][2], 0) + max(item["bbox"][1] - at[1], at[1] - item["bbox"][3], 0))
                owners.add(nearest["owner"])
            else:
                owners.update(item["owner"] for item in candidates)
        return sorted(owners, key=str)

    def _history(self, problems, amount=1.5, radius=1.0):
        for problem in problems:
            x, y = problem["at"]
            iy, ix = self.node_of(x, y)
            span = int(math.ceil(radius / self.step))
            for layer in self.history:
                self.history[layer][max(iy - span, 0):iy + span + 1, max(ix - span, 0):ix + span + 1] += amount

    def settle(self, nets, deadline, *, limit=4, soft_first=True):
        """Rip-up and re-route: each net named is taken up and laid again, crossing others at a price; whatever it
        crosses is taken up and queued in turn. A net is laid cleanly first when it was only a victim."""
        queue = [(net, soft_first) for net in nets]
        counts, reports = {}, {}
        while queue and time.time() < deadline:
            net, soft = queue.pop(0)
            counts[net] = counts.get(net, 0) + 1
            for owner in sorted(self.owners(net), key=str):
                self.rip(owner)
            report = self.route_net(net, soft=soft, deadline=deadline)
            reports[net] = report
            for victim in report["ripped"]:
                victim_net = victim[0] if isinstance(victim, tuple) else victim
                if victim_net not in self.plane_nets and all(entry[0] != victim_net for entry in queue):
                    queue.append((victim_net, False))
            if report["missing"] and counts[net] < limit and all(entry[0] != net for entry in queue):
                queue.append((net, True))
        open_nets = {net: report["missing"] for net, report in reports.items() if report["missing"]}
        return {"rounds": sum(counts.values()), "open": open_nets, "left": [entry[0] for entry in queue], "counts": counts}


    def net_cost(self, net, via_weight=4.0):
        """Track length of a net's routed copper plus a price for each via: what the detour pass tries to lower."""
        length, vias = 0.0, 0
        for item in self.items.values():
            if item["net"] != net:
                continue
            if item["kind"] == "seg":
                length += math.dist(item["geom"][:2], item["geom"][2:4])
            else:
                vias += 1
        return length + via_weight * vias, length, vias

    def reroute(self, net, *, via_weight=4.0, gain=0.5):
        """Detour pass for one net: take it up, lay it again with everything else in place, keep the shorter of the two."""
        before = [dict(item) for item in self.items.values() if item["owner"] == net]
        if not before:
            return {"net": net, "kept": "nothing to do"}
        old_cost, old_length, old_vias = self.net_cost(net, via_weight)
        self.rip(net)
        report = self.route_net(net)
        new_cost, new_length, new_vias = self.net_cost(net, via_weight)
        if not report["missing"] and new_cost < old_cost - gain:
            return {"net": net, "kept": "new", "lengthMm": [round(old_length, 1), round(new_length, 1)], "vias": [old_vias, new_vias]}
        self.rip(net)
        mark = self.board.mark()
        for item in before:
            if item["kind"] == "seg":
                ax, ay, bx, by, width = item["geom"]
                self.board.add_track(net, [(ax, ay), (bx, by)], item["layers"][0], width=width)
            else:
                self.board.add_via(net, item["geom"][:2])
        problems = self.board.check([net])
        self.register_laid(mark, net)
        return {"net": net, "kept": "old", "lengthMm": [round(old_length, 1), round(new_length, 1)], "vias": [old_vias, new_vias],
                "restoreProblems": problems[:3]}

    # ------------------------------------------------------------------ ground: a short track and a via into the plane
    def ground_pad(self, pad, *, net="GND", layer_name=None, reach=3.0, via_price=0.9, deadline=None, soft=False):
        layer = layer_name or pad["layers"][0]
        x1, y1, x2, y2 = pad["boxMm"]
        minor = min(x2 - x1, y2 - y1)
        width = min(self.width(net), max(0.2, minor)) if pad["shape"] != "circle" else self.width(net)
        window = self.net_window([pad], reach)
        iy0, iy1, ix0, ix1 = window
        nx = ix1 - ix0
        for attempt in range(3):
            maps = self.maps(net, width, window, soft=soft, layers=[layer])
            ways = self.access(pad, net, width, layer, window, soft=soft)
            if not ways:
                return {"pad": pad["pad"], "done": False, "why": "no way out of the pad"}
            sources = {}
            source_way = {}
            for way in ways:
                node = (way["node"][0] - iy0) * nx + (way["node"][1] - ix0)
                if node not in sources or way["cost"] < sources[node]:
                    sources[node] = way["cost"]
                    source_way[node] = way
            matrix, per_layer, _ = self.graph(maps, sources, vias=False)
            start = matrix.shape[0] - 1
            distance, previous = dijkstra(matrix, directed=True, indices=start, return_predecessors=True)
            field = distance[:per_layer].reshape(iy1 - iy0, nx)
            which = "hard" if soft else "full"
            price = np.where(maps["via_" + which], field + via_price, np.inf)
            existing = np.zeros_like(maps["via_full"])
            for item in self.items.values():
                if item["net"] == net and item["kind"] == "circle":
                    iy, ix = self.node_of(item["geom"][0], item["geom"][1])
                    if iy0 <= iy < iy1 and ix0 <= ix < ix1 and math.dist(self.node_xy(iy, ix), item["geom"][:2]) < 1e-3:
                        existing[iy - iy0, ix - ix0] = True
            price = np.where(existing, field, price)
            if not np.isfinite(price).any():
                return {"pad": pad["pad"], "done": False, "why": "no place for a via within reach"}
            target = int(np.argmin(price))
            chain = [target]
            while previous[chain[-1]] != start and previous[chain[-1]] >= 0:
                chain.append(int(previous[chain[-1]]))
            chain.reverse()
            nodes = self.smooth(maps, layer, [divmod(node, nx) for node in chain])
            mark = self.board.mark()
            way = source_way[chain[0]]
            if len(way["points"]) > 1:
                self.board.add_track(net, way["points"], layer, width=way["width"])
            line = self._polyline(window, nodes)
            if len(line) > 1:
                self.board.add_track(net, line, layer, width=width)
            via_at = self.node_xy(nodes[-1][0] + iy0, nodes[-1][1] + ix0)
            if not existing.ravel()[target]:
                self.board.add_via(net, via_at)
            problems = self.board.check([net])
            ripped = []
            if problems and soft:
                victims = self._victims(problems, net)
                if victims is not None:
                    for victim in victims:
                        ripped.append(victim)
                        self.rip(victim)
                    problems = self.board.check([net])
            if not problems:
                self.register_laid(mark, (net, pad["pad"]))
                return {"pad": pad["pad"], "done": True, "via": via_at, "lengthMm": round(float(price.ravel()[target]), 2), "ripped": ripped}
            self.board.undo(mark)
            for problem in problems[:6]:
                self.forbid.setdefault(net, []).append((problem["at"][0], problem["at"][1], 0.45))
            self.log.append({"net": net, "to": pad["pad"], "problems": problems[:3]})
        return {"pad": pad["pad"], "done": False, "why": "check: " + "; ".join(f'{p["kind"]} vs {p.get("other")}' for p in problems[:3])}

VARIANT_SETTINGS = {
    # four layers: parts and most signals on the front, In1 a solid ground plane (never routed), In2 the +3.3VA plane
    "JLCPCB": dict(
        step=0.325,
        route_layers=("F.Cu", "In2.Cu", "B.Cu"),
        plane_nets=("GND", "+3.3VA"),
        widths={"+3.3V": 0.5, "+5V": 0.5, "/VBUS": 0.5},
        layer_cost={
            "Default": {"F.Cu": 1.0, "B.Cu": 1.1, "In2.Cu": 4.0},
            "USB": {"F.Cu": 1.0, "B.Cu": 1.2, "In2.Cu": 4.0},
            "Analog": {"F.Cu": 1.0, "B.Cu": 1.6, "In2.Cu": 4.0},
            "Power": {"F.Cu": 1.0, "In2.Cu": 3.0, "B.Cu": 1.1},
        },
        via_cost={"Default": 3.0, "USB": 4.0, "Analog": 12.0, "Power": 3.0},
    ),
    # two layers, EPDC Annex A limits (0.30 mm tracks, 0.254 mm gaps, 1.0/0.4 mm vias plated with conductive paste):
    # parts and nearly every track on the front, the back kept as the ground pour, a via only where nothing else goes
    "EPDC": dict(
        step=0.325,
        route_layers=("F.Cu", "B.Cu"),
        plane_nets=("GND",),
        widths={"+3.3V": 0.5, "+5V": 0.5, "/VBUS": 0.5, "+3.3VA": 0.4, "/5V_FILT": 0.4, "GND": 0.4},
        layer_cost={
            "Default": {"F.Cu": 1.0, "B.Cu": 1.3},
            "USB": {"F.Cu": 1.0, "B.Cu": 2.5},
            "Analog": {"F.Cu": 1.0, "B.Cu": 3.0},
            "Power": {"F.Cu": 1.0, "B.Cu": 1.5},
        },
        via_cost={"Default": 6.0, "USB": 10.0, "Analog": 15.0, "Power": 8.0},
    ),
}


def make_router(board, base_path, variant, **overrides):
    """The router with a variant's settings, and a price on digital tracks beside the analogue pads on the front."""
    settings = dict(VARIANT_SETTINGS[variant])
    settings.update(overrides)
    made = Router(board, base_path, **settings)
    near = np.zeros((made.ny, made.nx), bool)
    grid_x = made.x0 + np.arange(made.nx) * made.step
    grid_y = made.y0 + np.arange(made.ny) * made.step
    for pad in board.pads():
        if board.rules(pad["net"])["net_class"] != "Analog":
            continue
        x1, y1, x2, y2 = pad["boxMm"]
        dx = np.maximum(np.maximum(x1 - grid_x[None, :], grid_x[None, :] - x2), 0)
        dy = np.maximum(np.maximum(y1 - grid_y[:, None], grid_y[:, None] - y2), 0)
        near |= np.hypot(dx, dy) < 1.0
    guard = (1.0 + 3.0 * near).astype(np.float32)
    for net_class in ("Default", "USB"):
        if "F.Cu" in made.penalty:
            made.penalty["F.Cu"][net_class] = guard
    return made
