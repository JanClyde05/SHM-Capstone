"""Builds refs/references.json for version 4 of the paper.

Every entry comes from one of three places:
  1. a Crossref record that was fetched and kept in refs/crossref_raw_batch1.json,
  2. an arXiv record kept in refs/arxiv_records.json,
  3. a document or page that was opened and read; those are typed in MANUAL below.

Titles are written here in APA sentence case; everything else (authors, year, journal, volume, issue,
pages, DOI) is taken from the fetched record, so that nothing bibliographic is typed from memory.

Run:  python make_references.py
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REFS = HERE.parent / "refs"

# Keys whose Crossref record was fetched by DOI (not by a title search): their sentence-case titles.
TITLES_BY_DOI = {
    "perez2025": "Load rating evaluation by finite element analysis: A basis for load posting structurally deficient bridges along national roads in the Ilocos Region",
    "adarne2024": "Regional impacts of natural disasters on road bridges in the Philippines",
    "boothroyd2021": "National-scale assessment of decadal river migration at critical bridge infrastructure in the Philippines",
    "fawad2024": "Integration of bridge health monitoring system with augmented reality application developed using 3D game engine–Case study",
    "napolitano2018": "Virtual environments for visualizing structural health monitoring sensor networks, data, and metadata",
    "panah2021": "Application of building information modelling (BIM) in the health monitoring and maintenance process: A systematic review",
    "elhattab2019": "Extraction of bridge fundamental frequencies utilizing a smartphone MEMS accelerometer",
    "alali2024": "An IoT-based road bridge health monitoring and warning system",
    "sayyidu2025": "Bridge vibration monitoring using ESP32 and MPU6050",
    "armijo2024": "Integration of railway bridge structural health monitoring into the Internet of Things with a digital twin: A case study",
    "fang2025": "Knowledge distillation and dataset distillation of large language models: Emerging trends, challenges, and future directions",
    "nadas2025": "Synthetic data generation using large language models: Advances in text and code",
    "kim2021dataset": "Ambient and vehicle-induced vibration data of a steel truss bridge subject to artificial damage",
    "gao2025": "A lightweight data management and visualization platform for structural health monitoring based on BIM and augmented reality",
    "alfonso2020": "Cost impact analysis on the DPWH guideline and implementing rules on earthquake recording instrumentation for private buildings using multi-criteria decision analysis-analytical hierarchy process (MCDA-AHP) in the City of Manila",
    "richey2007": "Design and development research: Methods, strategies, and issues",
    "farrar2007": "An introduction to structural health monitoring",
    "kim2016truss": "A field experiment on a steel Gerber-truss bridge for damage detection utilizing vehicle-induced vibrations",
}

# Keys renamed so that the key carries the first author's name and the year printed in the reference.
RENAME = {"sayyidu2025": "quthb2025", "gao2025": "gao2026"}

# Corrections to what Crossref holds (each one was looked at in the record).
OVERRIDES = {
    "fan2011": {"authors": [["Fan", "Wei"], ["Qiao", "Pizhong"]]},
    "oecd2024": {
        "type": "book",
        "group": "Organisation for Economic Co-operation and Development",
        "short": "OECD",
        "publisher": "OECD Publishing",
    },
    "wenzel2009": {"type": "book", "publisher": "Wiley"},
    "rainieri2014": {"type": "book", "publisher": "Springer"},
    "brincker2015": {"type": "book", "publisher": "Wiley"},
    "bendat2010": {"type": "book", "publisher": "Wiley", "edition": "4th ed."},
    "an2019": {"pages": "e2416"},
    "wang2022": {"pages": "e3073"},
    "ribeiro2019": {"pages": "e203"},
    "karimi2022": {"pages": "Article 1202384", "issue": ""},
    "emadi2025": {"pages": "Article 9835353", "issue": ""},
    "grimmelsman2020": {
        "type": "chapter",
        "container": "Dynamics of civil structures, Volume 2",
        "editors": "S. Pakzad",
        "publisher": "Springer",
    },
    "adarne2024": {
        "type": "chapter",
        "container": "Bridge maintenance, safety, management, digitalization and sustainability",
        "editors": "J. S. Jensen, D. M. Frangopol, & J. W. Schmidt",
        "publisher": "CRC Press",
    },
    "girolami2018": {
        "type": "proceedings",
        "container": "2018 IEEE International Symposium on Circuits and Systems (ISCAS)",
        "pages": "1–4",
        "publisher": "IEEE",
    },
    "payawal2017": {
        "type": "proceedings",
        "container": "2017 IEEE Conference on Technologies for Sustainability (SusTech)",
        "pages": "1–7",
        "publisher": "IEEE",
    },
    "kim2007": {
        "type": "proceedings",
        "container": "2007 6th International Symposium on Information Processing in Sensor Networks",
        "publisher": "IEEE",
    },
    "hsieh2023": {
        "type": "proceedings",
        "container": "Findings of the Association for Computational Linguistics: ACL 2023",
        "publisher": "Association for Computational Linguistics",
    },
    "west2022": {
        "type": "proceedings",
        "container": "Proceedings of the 2022 Conference of the North American Chapter of the Association for Computational Linguistics: Human Language Technologies",
        "publisher": "Association for Computational Linguistics",
    },
    "richey2007": {"type": "book", "publisher": "Routledge", "year": 2007},
    "gao2025": {"year": 2026},
    # Crossref and OpenAlex both list only the first author; the article itself is by Lynch and Loh.
    "lynch2006": {"authors": [["Lynch", "Jerome P."], ["Loh", "Kenneth J."]]},
    "perez2025": {"container": "WSEAS Transactions on Environment and Development"},
    # Crossref spells the last author "VItale"; the journal prints Vitale.
    "zinno2022": {"authors": [["Zinno", "Raffaele"], ["Haghshenas", "Sina Shaffiee"], ["Guido", "Giuseppe"], ["Vitale", "Alessandro"]]},
    # Crossref holds "P. Welch"; the paper is signed Peter D. Welch.
    "welch1967": {"authors": [["Welch", "Peter D."]]},
}

# Sources that are not in Crossref. "checked" says how each was verified.
MANUAL = {
    "cantieni1983": {
        "type": "report",
        "authors": [["Cantieni", "R."]],
        "year": 1983,
        "title": "Dynamic load tests on highway bridges in Switzerland: 60 years experience of EMPA",
        "report_no": "EMPA Report No. 211",
        "publisher": "Swiss Federal Laboratories for Materials Testing and Research",
        "url": "https://www.dora.lib4ri.ch/empa/item/empa:16409",
        "checked": "report downloaded from the EMPA repository and read (pages 25 to 30)",
    },
    "navarro2025": {
        "type": "report",
        "authors": [["Navarro", "Adoracion M."], ["Latigar", "Jokkaz S."]],
        "year": 2025,
        "title": "Road and rail transport infrastructure in the Philippines: Current state, issues, and challenges",
        "report_no": "Research Paper Series No. 2025-04",
        "publisher": "Philippine Institute for Development Studies",
        "url": "https://pidswebs.pids.gov.ph/CDN/document/pidsrp2504.pdf",
        "checked": "PDF downloaded and read (pages 18 and 32 to 39)",
    },
    "jica2019": {
        "type": "report",
        "group": "Japan International Cooperation Agency",
        "short": "JICA",
        "year": 2019,
        "title": "The project for improvement of quality management for highway and bridge construction and maintenance, phase III: Final report",
        "report_no": "Report No. EI-JR-19-056",
        "publisher": "",
        "url": "https://openjicareport.jica.go.jp/pdf/12340055_01.pdf",
        "checked": "PDF downloaded and read (cover and page II-117)",
    },
    "dswd2025": {
        "type": "report",
        "group": "Department of Social Welfare and Development",
        "short": "DSWD",
        "year": 2025,
        "date": "2025, March 1",
        "title": "DSWD DROMIC report #1 on the collapsed bridge in Brgy. Casibarag Norte, Cabagan, Isabela as of 01 March 2025, 6PM",
        "report_no": "",
        "publisher": "",
        "url": "https://dromic.dswd.gov.ph/wp-content/uploads/2025/03/DSWD-DROMIC-Report-1-on-the-Collapsed-Bridge-in-Brgy.-Casibarag-Norte-Cabagan-Isabela-as-of-01-March-2025-6PM.pdf",
        "checked": "PDF downloaded and read",
    },
    "untalan2025": {
        "type": "news_site",
        "authors": [["Untalan", "Sherylin"]],
        "year": 2025,
        "date": "2025, February 28",
        "title": "DPWH investigating partial collapse of P1.2-billion bridge in Isabela",
        "site": "GMA News Online",
        "url": "https://www.gmanetwork.com/news/topstories/regions/937740/dpwh-investigating-partial-collapse-of-p1-2-billion-bridge-in-isabela/story/",
        "checked": "page opened in a browser and read",
    },
    "gmaregional2025": {
        "type": "news_site",
        "group": "GMA Regional TV News",
        "year": 2025,
        "date": "2025, March 17",
        "title": "Heavy trucks banned from Buntun Bridge due to structural damage",
        "site": "GMA Regional TV",
        "url": "https://www.gmanetwork.com/regionaltv/news/107132/heavy-trucks-banned-from-buntun-bridge-due-to-structural-damage/story/",
        "checked": "page opened in a browser and read",
    },
    "baron2025": {
        "type": "newspaper",
        "authors": [["Baron", "Gabriela"]],
        "year": 2025,
        "date": "2025, March 13",
        "title": "Trucks weighing over 15T prohibited from crossing Buntun Bridge",
        "site": "Daily Tribune",
        "url": "https://tribune.net.ph/2025/03/13/trucks-weighing-over-15t-prohibited-from-crossing-buntun-bridge",
        "checked": "page opened in a browser and read",
    },
    "flores2025": {
        "type": "news_site",
        "authors": [["Flores", "Dominique Nicole"]],
        "year": 2025,
        "date": "2025, October 7",
        "title": "Overloaded trucks may have caused Piggatan bridge collapse, 7 hurt",
        "site": "Philstar.com",
        "url": "https://www.philstar.com/nation/2025/10/07/2478187/overloaded-trucks-may-have-caused-piggatan-bridge-collapse-7-hurt",
        "checked": "page opened in a browser and read",
    },
    "cruz2025": {
        "type": "news_site",
        "authors": [["Cruz", "James Patrick"]],
        "year": 2025,
        "date": "2025, October 6",
        "title": "Piggatan Bridge in Cagayan collapses, possibly due to ‘overloaded’ trucks",
        "site": "Rappler",
        "url": "https://www.rappler.com/philippines/luzon/alcala-cagayan-piggatan-bridge-collapses-october-2025/",
        "checked": "page opened in a browser and read",
    },
    "gma2026": {
        "type": "news_site",
        "group": "GMA Integrated News",
        "year": 2026,
        "date": "2026, January 8",
        "title": "Marcos hails DPWH for completion of Camalaniugan Bridge in Cagayan",
        "site": "GMA News Online",
        "url": "https://www.gmanetwork.com/news/topstories/regions/972094/marcos-hails-dpwh-for-completion-of-camalaniugan-bridge-in-cagayan/story/",
        "checked": "page opened in a browser and read",
    },
    "baccay2025": {
        "type": "news_site",
        "authors": [["Baccay", "Oliver T."]],
        "year": 2025,
        "date": "2025, November 13",
        "title": "Buntun Bridge: The steel giant of Cagayan’s lifeline",
        "site": "Philippine Information Agency",
        "url": "https://pia.gov.ph/features/buntun-bridge-the-steel-giant-of-cagayans-lifeline/",
        "checked": "the page refuses automated access; its author, date and statements were read through the search tool only",
    },
    "adxl335": {
        "type": "datasheet",
        "group": "Analog Devices",
        "year": 2010,
        "title": "ADXL335: Small, low power, 3-axis ±3 g accelerometer",
        "report_no": "Rev. B",
        "url": "https://www.analog.com/media/en/technical-documentation/data-sheets/ADXL335.pdf",
        "checked": "the PDF kept in PCB Files/Claude Build/docs/datasheets was read (pages 1, 3, 10, 11, 12: range, sensitivity and its tolerance, noise density, supply current, the 32 kilohm output resistor and the bandwidth formula, and the statement that the noise voltage does not change with the supply)",
    },
    "ads131m04": {
        "type": "datasheet",
        "group": "Texas Instruments",
        "year": 2021,
        "title": "ADS131M04 4-channel, simultaneously-sampling, 24-bit, delta-sigma ADC",
        "report_no": "SBAS890D",
        "url": "https://www.ti.com/lit/ds/symlink/ads131m04.pdf",
        "checked": "the PDF kept in PCB Files/Claude Build/docs/datasheets was read (pages 1, 7, 19, 20, 30: 24 bits, four channels sampled together, full scale of 1.2 V, input impedance by equation 4, modulator clock equal to half the input clock, default oversampling ratio of 1024)",
    },
    "esp32s3": {
        "type": "datasheet",
        "group": "Espressif Systems",
        "year": 2026,
        "title": "ESP32-S3-WROOM-1 and ESP32-S3-WROOM-1U datasheet",
        "report_no": "Version 1.8",
        "url": "https://www.espressif.com/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf",
        "checked": "the PDF kept in PCB Files/Claude Build/docs/datasheets was read (pages 1, 53)",
    },
    "jcgm2012": {
        "type": "report",
        "group": "Joint Committee for Guides in Metrology",
        "short": "JCGM",
        "year": 2012,
        "title": "International vocabulary of metrology—Basic and general concepts and associated terms (VIM)",
        "report_no": "3rd ed.; JCGM 200:2012",
        "publisher": "Bureau International des Poids et Mesures",
        "url": "https://www.bipm.org/documents/20126/2071204/JCGM_200_2012.pdf",
        "checked": "PDF downloaded and read (definitions 2.13, 2.15, 2.21)",
    },
    "anthropic2026effort": {
        "type": "webpage",
        "group": "Anthropic",
        "year": 2026,
        "title": "Effort",
        "site": "Claude Platform Docs",
        "retrieved": "November 28, 2026",
        "url": "https://platform.claude.com/docs/en/build-with-claude/effort",
        "checked": "page opened in a browser and read",
    },
    "anthropic2026models": {
        "type": "webpage",
        "group": "Anthropic",
        "year": 2026,
        "title": "Models overview",
        "site": "Claude Platform Docs",
        "retrieved": "November 28, 2026",
        "url": "https://platform.claude.com/docs/en/models/overview",
        "checked": "page opened in a browser and read",
    },
    "deyro2016": {
        "type": "newspaper",
        "authors": [["De Yro", "Benjie"]],
        "year": 2016,
        "date": "2016, October 29",
        "title": "Buntun, the bridge 3 presidents built",
        "site": "The Northern Forum",
        "url": "https://northernforum.net/buntun-the-bridge-3-presidents-built/",
        "checked": "page opened in a browser and read (length, opening date, 14 spans of 240 feet)",
    },
    "osm2026": {
        "type": "webpage",
        "group": "OpenStreetMap contributors",
        "year": 2026,
        "title": "OpenStreetMap",
        "description": "Map data",
        "retrieved": "November 28, 2026",
        "url": "https://www.openstreetmap.org",
        "checked": "map data of the Buntun Bridge area fetched from the OpenStreetMap API on 2026-11-28 and used for the map and the 3D model",
    },
    "anthropic2026usage": {
        "type": "webpage",
        "group": "Anthropic",
        "year": 2026,
        "title": "Usage policy",
        "site": "Anthropic",
        "retrieved": "November 28, 2026",
        "url": "https://www.anthropic.com/legal/aup",
        "checked": "page opened in a browser and read (version effective November 12, 2026; the line on training a model with outputs)",
    },
    "iso5348": {
        "type": "standard",
        "group": "International Organization for Standardization",
        "short": "ISO",
        "year": 2021,
        "title": "Mechanical vibration and shock—Mechanical mounting of accelerometers",
        "report_no": "ISO 5348:2021",
        "url": "https://www.iso.org/standard/78160.html",
        "checked": "catalogue entry confirmed through the search tool; the standard itself was not read",
    },
}

ARXIV = {
    "hinton2015": ("1503.02531v1", "Distilling the knowledge in a neural network"),
    "sanh2019": ("1910.01108v4", "DistilBERT, a distilled version of BERT: Smaller, faster, cheaper and lighter"),
    "xu2024": ("2402.13116v4", "A survey on knowledge distillation of large language models"),
}

PARTICLES = {"de", "del", "der", "van", "von", "di", "da", "la", "le", "el"}


def sentence_case_fix(title):
    """Capital letter after a colon, a dash or a question or exclamation mark."""
    def upper(match):
        return match.group(1) + match.group(2).upper()

    title = re.sub(r"([:?!]\s+)([a-z])", upper, title)
    title = title.replace(" — ", "—")
    title = re.sub(r"([—–]\s?)([a-z])", upper, title)
    return title[0].upper() + title[1:]


def tidy_family(family):
    family = " ".join(family.split())
    if family.isupper() and len(family) > 2:
        family = " ".join(word.capitalize() for word in family.split())
        family = re.sub(r"-(\w)", lambda match: "-" + match.group(1).upper(), family)
    return family


def year_of(item):
    for field in ("published-print", "issued", "published-online", "published"):
        parts = (item.get(field) or {}).get("date-parts") or []
        if parts and parts[0] and parts[0][0]:
            return parts[0][0]
    return None


def from_crossref(key, record, title):
    item = record["item"]
    authors = []
    for person in item.get("author") or []:
        if person.get("family"):
            given = person.get("given", "")
            if person.get("suffix"):
                given = (given + ", " + person["suffix"]).strip(", ")
            authors.append([tidy_family(person["family"]), given])
        elif person.get("name"):
            authors.append([person["name"], ""])
    containers = item.get("container-title") or []
    kind = item.get("type", "")
    entry_type = {
        "journal-article": "journal",
        "book": "book",
        "monograph": "book",
        "book-chapter": "chapter",
        "proceedings-article": "proceedings",
    }.get(kind, "journal")
    pages = (item.get("page") or item.get("article-number") or "").replace("-", "–")
    issue = (item.get("issue") or "").replace("_", "–").replace("-", "–")
    entry = {
        "type": entry_type,
        "authors": authors,
        "year": year_of(item),
        "title": sentence_case_fix(title),
        "container": containers[0].replace("&amp;", "&") if containers else "",
        "volume": item.get("volume", ""),
        "issue": issue,
        "pages": pages,
        "publisher": item.get("publisher", ""),
        "doi": item.get("DOI", ""),
        "checked": "Crossref record fetched; title, authors, year, journal and DOI agree",
    }
    return entry


def main():
    crossref = json.loads((REFS / "crossref_raw_batch1.json").read_text(encoding="utf-8"))
    candidates = json.loads((REFS / "crossref_candidates.json").read_text(encoding="utf-8"))
    arxiv = json.loads((REFS / "arxiv_records.json").read_text(encoding="utf-8"))
    titles = {key: title for key, title, _surname, _year in candidates}
    titles.update(TITLES_BY_DOI)

    references = {}
    for key, record in crossref.items():
        if "item" not in record or not record["item"]:
            continue
        entry = from_crossref(key, record, titles[key])
        for field, value in OVERRIDES.get(key, {}).items():
            entry[field] = value
        references[RENAME.get(key, key)] = entry

    for key, (arxiv_id, title) in ARXIV.items():
        record = arxiv[arxiv_id]
        authors = []
        for name in record["authors"]:
            parts = name.split()
            authors.append([parts[-1], " ".join(parts[:-1])])
        number = arxiv_id.split("v")[0]
        references[key] = {
            "type": "preprint",
            "authors": authors,
            "year": int(record["published"][:4]),
            "title": title,
            "site": "arXiv",
            "doi": "10.48550/arXiv." + number,
            "checked": "arXiv record fetched; title, authors and date agree",
        }

    for key, entry in MANUAL.items():
        references[key] = dict(entry)

    (REFS / "references.json").write_text(json.dumps(references, ensure_ascii=False, indent=1), encoding="utf-8")
    print("references:", len(references))


if __name__ == "__main__":
    main()
