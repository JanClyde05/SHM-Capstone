"""Checks the decision rules of the firmware's calibration commands on a PC.

    python tools/check_calibration_logic.py        (standard library only)

What this is: the rules of takePose() and solve() in firmware/SHM_Claude/calibration.cpp written again in Python,
fed with the resting readings that the simulated front end's sensors would give (sim_frontend.cpp: an offset and a
scale error per axis). It answers one question: do the rules accept a right calibration and name each kind of
mistake? It does NOT test the compiled firmware, and no sensor is involved.

If calibration.cpp changes, change this file with it.
"""
import copy

COUNTS_PER_G = 8134.7
POSES = ["+X", "-X", "+Y", "-Y", "+Z", "-Z"]
SENSORS = "ABC"
AXES = "XYZ"
SCALE_TOLERANCE = 0.25  # calibration.cpp
FLAT_RATIO = 0.30       # calibration.cpp

# board.h, SHM_NODE_AXES: node[i] = sign[i] * chip[source[i]]
TRUE_MAP = [
    {"source": [0, 1, 2], "sign": [+1, +1, +1]},
    {"source": [1, 0, 2], "sign": [-1, +1, +1]},
    {"source": [1, 0, 2], "sign": [+1, -1, +1]},
]
# sim_frontend.cpp, chip axes X, Y, Z of sensors A, B, C
OFFSET_G = [[-0.023, -0.102, 0.018], [-0.118, -0.032, -0.089], [-0.042, 0.003, -0.144]]
SCALE = [[1.021, 0.985, 0.962], [0.978, 1.034, 1.012], [1.008, 0.969, 1.041]]


def pose_means(up_pose, firmware_map, offsets, hardware_map=TRUE_MAP):
    """Mean record of each sensor (counts, in the frame the firmware believes it writes) with the node at rest."""
    node = [0.0, 0.0, 0.0]
    node[AXES.index(up_pose[1])] = 1.0 if up_pose[0] == "+" else -1.0
    means = []
    for sensor in range(3):
        chip = [0.0, 0.0, 0.0]
        for i in range(3):  # what each chip output really sees
            chip[hardware_map[sensor]["source"][i]] = hardware_map[sensor]["sign"][i] * node[i]
        reading = [chip[k] * SCALE[sensor][k] + offsets[sensor][k] for k in range(3)]
        means.append([
            firmware_map[sensor]["sign"][i] * reading[firmware_map[sensor]["source"][i]] * COUNTS_PER_G
            for i in range(3)
        ])
    return means


def take_pose(state, text, means):
    """takePose() without its stillness check (the means here are exact)."""
    name = text.strip()
    force = name.upper().endswith(" FORCE")
    if force:
        name = name[:-6].strip()
    if name.upper() not in POSES:
        return "refused: not a position"
    pose = POSES.index(name.upper())
    strongest = 0
    for axis in (1, 2):
        if abs(means[0][axis]) > abs(means[0][strongest]):
            strongest = axis
    wrong_axis = strongest != pose // 2
    wrong_way = (not wrong_axis) and ((means[0][strongest] > 0) != (pose % 2 == 0))
    if (wrong_axis or wrong_way) and not force:
        return "refused: " + ("gravity on node " + AXES[strongest] if wrong_axis else "node " + AXES[strongest] + " the other way")
    state[pose] = means
    return "stored"


def solve(state):
    """solve(): returns ("saved", calibration) or ("not saved", list of problems)."""
    missing = [POSES[i] for i in range(6) if i not in state]
    if missing:
        return "not saved", ["position " + missing[0] + " has not been taken"]
    offset = [[0.0] * 3 for _ in range(3)]
    scale = [[0.0] * 3 for _ in range(3)]
    problems = []
    for axis in range(3):
        as_given, reversed_ = "", ""
        ratio = [0.0, 0.0, 0.0]
        for sensor in range(3):
            up = state[2 * axis][sensor][axis]
            down = state[2 * axis + 1][sensor][axis]
            offset[sensor][axis] = (up + down) / 2 / COUNTS_PER_G
            ratio[sensor] = scale[sensor][axis] = (up - down) / 2 / COUNTS_PER_G
            if abs(ratio[sensor]) >= FLAT_RATIO:
                if ratio[sensor] < 0:
                    reversed_ += SENSORS[sensor]
                else:
                    as_given += SENSORS[sensor]
        if len(reversed_) == 3:
            problems.append("node " + AXES[axis] + ": all three reversed")
            continue
        if reversed_:
            problems.append("node " + AXES[axis] + ": sensor " + reversed_ + " reversed")
        for sensor in range(3):
            if abs(ratio[sensor]) < FLAT_RATIO:
                problems.append("sensor " + SENSORS[sensor] + " axis " + AXES[axis] + " hardly changes")
            elif ratio[sensor] > 0 and abs(ratio[sensor] - 1) > SCALE_TOLERANCE:
                problems.append("sensor " + SENSORS[sensor] + " axis " + AXES[axis] + ": scale out of range")
    if problems:
        return "not saved", problems
    return "saved", {"offset_g": offset, "scale": scale}


def run(firmware_map=TRUE_MAP, offsets=OFFSET_G, said=None, force=False):
    """`said` maps the position the node is really in to the command the person sends."""
    state, refused = {}, []
    for real_pose in POSES:
        command = (said or {}).get(real_pose, real_pose)
        reply = take_pose(state, command + (" FORCE" if force else ""), pose_means(real_pose, firmware_map, offsets))
        if reply != "stored":
            refused.append(real_pose)
    verdict, detail = solve(state)
    return refused, verdict, detail


def main():
    results = []

    def expect(title, passed, seen):
        results.append(passed)
        print(("pass  " if passed else "FAIL  ") + title + "\n        " + str(seen))

    refused, verdict, detail = run()
    right = verdict == "saved" and not refused
    if right:  # the calibration must give back the sensors' offsets and scales, turned into the node frame
        for sensor in range(3):
            for i in range(3):
                k, sign = TRUE_MAP[sensor]["source"][i], TRUE_MAP[sensor]["sign"][i]
                right = right and abs(detail["offset_g"][sensor][i] - sign * OFFSET_G[sensor][k]) < 1e-9
                right = right and abs(detail["scale"][sensor][i] - SCALE[sensor][k]) < 1e-9
    expect("1  everything right: accepted, offsets and scales recovered", right, (refused, verdict))

    swapped = {"+X": "-X", "-X": "+X"}
    refused, verdict, detail = run(said=swapped)
    expect("2  +X and -X swapped by the person: both positions refused", refused == ["+X", "-X"], (refused, verdict))
    refused, verdict, detail = run(said=swapped, force=True)
    expect("2b the same with FORCE: solve names the axis", verdict == "not saved" and detail == ["node X: all three reversed"], detail)

    wrong_sign = copy.deepcopy(TRUE_MAP)
    wrong_sign[1]["sign"][0] = +1
    refused, verdict, detail = run(firmware_map=wrong_sign)
    expect("3  wrong sign in the map for sensor B, node X: named", detail == ["node X: sensor B reversed"], detail)

    wrong_source = copy.deepcopy(TRUE_MAP)
    wrong_source[2]["source"] = [0, 1, 2]
    refused, verdict, detail = run(firmware_map=wrong_source)
    expect("4  sensor C's X and Y taken from the wrong chip outputs: named",
           detail == ["sensor C axis X hardly changes", "sensor C axis Y hardly changes"], detail)

    all_reversed = copy.deepcopy(TRUE_MAP)
    for entry in all_reversed:
        entry["sign"][1] = -entry["sign"][1]
    refused, verdict, detail = run(firmware_map=all_reversed)
    expect("5  node Y reversed for all three in the map: both Y positions refused", refused == ["+Y", "-Y"], (refused, verdict))
    refused, verdict, detail = run(firmware_map=all_reversed, force=True)
    expect("5b the same with FORCE: solve names the axis", detail == ["node Y: all three reversed"], detail)

    extreme = copy.deepcopy(OFFSET_G)
    extreme[0] = [-0.45, 0.10, -0.95]  # sensor A near the data sheet's limits of 0.5 g (X, Y) and 1 g (Z)
    refused, verdict, detail = run(offsets=extreme)
    expect("6  a sensor with offsets near the data sheet's limits: right positions are refused", len(refused) > 0, refused)
    refused, verdict, detail = run(offsets=extreme, force=True)
    expect("6b the same with FORCE: accepted", verdict == "saved" and not refused, (refused, verdict))

    print("\n" + ("ALL PASSED" if all(results) else "SOME FAILED") + f" ({sum(results)} of {len(results)})")
    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
