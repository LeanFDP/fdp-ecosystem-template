#!/usr/bin/env python3
"""Read fdp.config.json, the single place where an FDP ecosystem is described.

    from fdpconfig import CONFIG, ROOT, INDEX_FILE      # in Python scripts
    python3 scripts/fdpconfig.py get siteUrl              # in shell / workflows
    python3 scripts/fdpconfig.py get theme.light.primary
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = json.loads((ROOT / "fdp.config.json").read_text())

INDEX_FOLDER = CONFIG["indexFolder"]
INDEX_FILE = ROOT / "fdp" / INDEX_FOLDER / "catalog.ttl"
BASE_IRI = CONFIG["baseIri"]
SITE_URL = CONFIG["siteUrl"]
NAME = CONFIG["name"]
REPOSITORY = CONFIG["repository"]


def index_root():
    """The IRI of this FDP: the subject of fdp:hasCatalog in the index file.

    New FDPs name it with a hash IRI in that file (<baseIri><indexFolder>/catalog.ttl#fdp), so it
    dereferences to the Turtle that describes it, like every catalog (catalog.ttl#catalog). Older
    FDPs name it after the folder (<baseIri><indexFolder>/); that is still the fallback."""
    from rdflib import Graph, URIRef  # imported here: shell callers of `get` need no rdflib
    g = Graph().parse(INDEX_FILE, format="turtle")
    roots = sorted({str(s) for s in g.subjects(URIRef("https://w3id.org/fdp/fdp-o#hasCatalog"), None)})
    return URIRef(roots[0] if roots else f"{BASE_IRI}{INDEX_FOLDER}/")


def get(path, default=None):
    node = CONFIG
    for part in path.split("."):
        if not isinstance(node, dict) or part not in node:
            return default
        node = node[part]
    return node


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "get":
        value = get(sys.argv[2])
        if value is None:
            sys.exit(f"fdp.config.json has no {sys.argv[2]}")
        print(json.dumps(value) if isinstance(value, (dict, list)) else value)
    else:
        sys.exit(__doc__)
