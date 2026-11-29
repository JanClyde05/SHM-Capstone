"""APA 7 formatting of the reference database of version 4: in-text citations and the reference list.

A reference is formatted into "runs": a list of (text, italic) pairs, so that the Word builder can set
journal and book titles in italics. plain(runs) gives the same entry as ordinary text.
"""
import re
import unicodedata

PARTICLES = {"de", "del", "der", "van", "von", "di", "da", "la", "le", "el", "dos", "das"}


def strip_accents(value):
    normal = unicodedata.normalize("NFKD", value)
    return "".join(character for character in normal if not unicodedata.combining(character))


def initials(given):
    """'James M. W.' -> 'J. M. W.'; 'Yi-Qing' -> 'Y.-Q.'; 'B. F., Jr.' -> 'B. F., Jr.'"""
    given = " ".join(given.replace("\u00a0", " ").replace(".", ". ").split())
    if not given:
        return ""
    suffix = ""
    match = re.search(r"[,\s]\s*(Jr\.?|Sr\.?|II|III|IV)$", given)
    if match:
        suffix = ", " + match.group(1).rstrip(".") + ("." if match.group(1).lower().startswith(("jr", "sr")) else "")
        given = given[: match.start()]
    parts = []
    for word in given.split(" "):
        if not word:
            continue
        pieces = [piece for piece in word.split("-") if piece]
        letters = []
        for piece in pieces:
            piece = piece.strip(".")
            if not piece:
                continue
            letters.append(piece[0].upper() + ".")
        if letters:
            parts.append("-".join(letters))
    return " ".join(parts) + suffix


def author_list(entry):
    """Authors as (family, initials); a group author as (name, '')."""
    if entry.get("group"):
        return [(entry["group"], "")]
    people = []
    for family, given in entry.get("authors") or []:
        people.append((family, initials(given)))
    return people


def reference_authors(entry):
    people = author_list(entry)
    if not people:
        return ""
    if entry.get("group"):
        return people[0][0]
    names = [f"{family}, {given}" if given else family for family, given in people]
    if len(names) == 1:
        return names[0]
    if len(names) == 2:
        return f"{names[0]}, & {names[1]}"
    if len(names) <= 20:
        return ", ".join(names[:-1]) + ", & " + names[-1]
    return ", ".join(names[:19]) + ", . . . " + names[-1]


def sort_key(entry):
    people = author_list(entry)
    names = []
    for family, given in people:
        names.append(strip_accents(family).lower().replace("-", " ") + " " + strip_accents(given).lower())
    return (names, entry.get("year") or 0, strip_accents(entry.get("title", "")).lower())


def doi_or_url(entry):
    if entry.get("doi"):
        return "https://doi.org/" + entry["doi"]
    return entry.get("url", "")


def date_text(entry, suffix=""):
    if entry.get("date"):
        year, rest = entry["date"].split(",", 1)
        return f"{year}{suffix},{rest}"
    return f'{entry.get("year", "n.d.")}{suffix}'


def reference_runs(entry, suffix=""):
    """One reference as (text, italic) runs."""
    kind = entry.get("type", "journal")
    runs = []

    def add(text, italic=False):
        if text:
            runs.append((text, italic))

    authors = reference_authors(entry)
    add(f"{authors}{'' if authors.endswith('.') else '.'} ({date_text(entry, suffix)}). ")
    title = entry["title"]
    closing = "" if title.endswith(("?", "!")) else "."
    link = doi_or_url(entry)

    if kind == "journal":
        add(f"{title}{closing} ")
        add(entry.get("container", ""), italic=True)
        if entry.get("volume"):
            add(", ")
            add(str(entry["volume"]), italic=True)
            if entry.get("issue"):
                add(f'({entry["issue"]})')
        if entry.get("pages"):
            add(f', {entry["pages"]}')
        add(". ")
    elif kind == "book":
        add(title, italic=True)
        if entry.get("edition"):
            add(f' ({entry["edition"]})')
        add(". ")
        publisher = entry.get("publisher", "")
        if publisher and publisher != entry.get("group"):
            add(f"{publisher}. ")
    elif kind == "chapter":
        add(f"{title}{closing} In ")
        if entry.get("editors"):
            plural = "Eds." if ("&" in entry["editors"] or "," in entry["editors"]) else "Ed."
            add(f'{entry["editors"]} ({plural}), ')
        add(entry.get("container", ""), italic=True)
        if entry.get("pages"):
            add(f' (pp. {entry["pages"]})')
        add(". ")
        if entry.get("publisher"):
            add(f'{entry["publisher"]}. ')
    elif kind == "proceedings":
        add(f"{title}{closing} In ")
        add(entry.get("container", ""), italic=True)
        if entry.get("pages"):
            add(f' (pp. {entry["pages"]})')
        add(". ")
        if entry.get("publisher"):
            add(f'{entry["publisher"]}. ')
    elif kind in ("report", "standard"):
        add(title, italic=True)
        if entry.get("report_no"):
            add(f' ({entry["report_no"]})')
        add(". ")
        publisher = entry.get("publisher", "")
        if publisher and publisher != entry.get("group"):
            add(f"{publisher}. ")
    elif kind == "datasheet":
        add(title, italic=True)
        if entry.get("report_no"):
            add(f' ({entry["report_no"]})')
        add(" [Data sheet]. ")
    elif kind == "news_site":
        add(title, italic=True)
        add(f'{closing} {entry.get("site", "")}. ')
    elif kind == "newspaper":
        add(f"{title}{closing} ")
        add(entry.get("site", ""), italic=True)
        add(". ")
    elif kind == "preprint":
        add(title, italic=True)
        add(f'{closing} {entry.get("site", "arXiv")}. ')
    elif kind == "webpage":
        add(title, italic=True)
        if entry.get("description"):
            add(f' [{entry["description"]}]')
        site = entry.get("site", "")
        if site and site != entry.get("group"):
            add(f"{closing} {site}. ")
        else:
            add(f"{closing} ")
        if entry.get("retrieved"):
            add(f'Retrieved {entry["retrieved"]}, from ')
    else:
        add(f"{title}{closing} ")
    add(link)
    return runs


def plain(runs):
    return "".join(text for text, _italic in runs)


class Citer:
    """Turns citation keys into APA in-text citations and remembers what was cited."""

    def __init__(self, references):
        self.references = references
        self.cited = []
        self.short_seen = set()
        self.labels = {}
        self.suffixes = {}

    def prepare(self, keys):
        """Works out 'et al.' labels and a/b suffixes for the set of keys that the paper cites."""
        keys = [key for key in dict.fromkeys(keys)]
        for key in keys:
            if key not in self.references:
                raise KeyError(f"citation key not in the reference database: {key}")
        base = {}
        for key in keys:
            entry = self.references[key]
            people = author_list(entry)
            if entry.get("group"):
                label = [people[0][0]]
            elif len(people) == 1:
                label = [people[0][0]]
            elif len(people) == 2:
                label = [people[0][0], people[1][0]]
            else:
                label = [people[0][0], "et al."]
            base[key] = label
        # Same label and year for different works: add names (three or more authors) or a letter.
        groups = {}
        for key in keys:
            entry = self.references[key]
            groups.setdefault((tuple(base[key]), entry.get("year")), []).append(key)
        for (label, _year), members in groups.items():
            if len(members) < 2:
                continue
            author_sets = {tuple(author_list(self.references[key])) for key in members}
            if len(author_sets) == 1 or label[-1] != "et al.":
                ordered = sorted(members, key=lambda key: strip_accents(self.references[key]["title"]).lower())
                for index, key in enumerate(ordered):
                    self.suffixes[key] = "abcdefgh"[index]
                continue
            for key in members:
                people = [family for family, _given in author_list(self.references[key])]
                others = [[family for family, _given in author_list(self.references[other])] for other in members if other != key]
                count = 1
                while count < len(people) and any(other[:count] == people[:count] for other in others):
                    count += 1
                shown = people[:count]
                if count < len(people):
                    base[key] = shown + ["et al."]
                else:
                    base[key] = shown
        self.labels = base
        self.cited = keys

    def name(self, key, narrative):
        entry = self.references[key]
        label = self.labels[key]
        if entry.get("group"):
            full = label[0]
            short = entry.get("short")
            if short:
                if key in self.short_seen or short in self.short_seen:
                    return short
                self.short_seen.add(short)
                return f"{full} ({short})" if narrative else f"{full} [{short}]"
            return full
        if label[-1] == "et al.":
            names = label[:-1]
            if len(names) == 1:
                return f"{names[0]} et al."
            return ", ".join(names) + ", et al."
        if len(label) == 1:
            return label[0]
        joiner = " and " if narrative else " & "
        return joiner.join(label)

    def year(self, key):
        entry = self.references[key]
        return f'{entry.get("year", "n.d.")}{self.suffixes.get(key, "")}'

    def parenthetical(self, items):
        """items: list of (key, locator or None). Returns text without the outer brackets."""
        ordered = sorted(items, key=lambda item: sort_key(self.references[item[0]]))
        parts = []
        previous_name, previous_plain = None, False
        for key, locator in ordered:
            name = self.name(key, narrative=False)
            if name == previous_name and previous_plain and not locator:
                # several works of the same author: (Anthropic, 2026a, 2026b)
                parts[-1] += f", {self.year(key)}"
                continue
            text = f"{name}, {self.year(key)}"
            if locator:
                text += f", {locator}"
            parts.append(text)
            previous_name, previous_plain = name, not locator
        return "; ".join(parts)

    def narrative(self, key, locator=None):
        entry = self.references[key]
        short = entry.get("short") if entry.get("group") else None
        if short and key not in self.short_seen and short not in self.short_seen:
            # first mention of a group author in running text: Full Name (SHORT, 2019)
            self.short_seen.add(short)
            text = f"{self.labels[key][0]} ({short}, {self.year(key)}"
        else:
            text = f"{self.name(key, narrative=True)} ({self.year(key)}"
        if locator:
            text += f", {locator}"
        return text + ")"

    def reference_list(self):
        ordered = sorted(self.cited, key=lambda key: sort_key(self.references[key]))
        return [(key, reference_runs(self.references[key], self.suffixes.get(key, ""))) for key in ordered]
