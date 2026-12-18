"""Extract flavour pairings (X & Y headings) from The Flavour Thesaurus.

Usage:
  pdftotext -layout "The Flavour Thesaurus - Niki Segnit.pdf" /tmp/book.txt
  python3 -I scripts/extract_pairings.py /tmp/book.txt src/data/pairings.json

Only flavour names, families and pairings are kept; all prose is discarded.
"""
import json
import re
import sys

FAMILIES = [
    ("Roasted", ["Chocolate", "Coffee", "Peanut"]),
    ("Meaty", ["Chicken", "Pork", "Black Pudding", "Liver", "Beef", "Lamb"]),
    ("Cheesy", ["Goat Cheese", "Washed-rind Cheese", "Blue Cheese", "Hard Cheese", "Soft Cheese"]),
    ("Earthy", ["Mushroom", "Eggplant", "Cumin", "Beet", "Potato", "Celery"]),
    ("Mustardy", ["Watercress", "Caper", "Horseradish"]),
    ("Sulfurous", ["Onion", "Garlic", "Truffle", "Cabbage", "Rutabaga", "Cauliflower", "Broccoli",
                   "Globe Artichoke", "Asparagus", "Egg"]),
    ("Marine", ["Shellfish", "White Fish", "Oyster", "Caviar", "Oily Fish"]),
    ("Brine & Salt", ["Anchovy", "Smoked Fish", "Bacon", "Prosciutto", "Olive"]),
    ("Green & Grassy", ["Saffron", "Anise", "Cucumber", "Dill", "Parsley", "Cilantro", "Avocado", "Pea",
                        "Bell Pepper", "Chili"]),
    ("Spicy", ["Basil", "Cinnamon", "Clove", "Nutmeg", "Parsnip"]),
    ("Woodland", ["Carrot", "Butternut Squash", "Chestnut", "Walnut", "Hazelnut", "Almond"]),
    ("Fresh Fruity", ["Cherry", "Watermelon", "Grape", "Rhubarb", "Tomato", "Strawberry", "Pineapple",
                      "Apple", "Pear"]),
    ("Creamy Fruity", ["Banana", "Melon", "Apricot", "Peach", "Coconut", "Mango"]),
    ("Citrusy", ["Orange", "Grapefruit", "Lime", "Lemon", "Ginger", "Cardamom"]),
    ("Berry & Bush", ["Rosemary", "Sage", "Juniper", "Thyme", "Mint", "Black Currant", "Blackberry"]),
    ("Floral Fruity", ["Raspberry", "Fig", "Rose", "Blueberry", "Coriander Seed", "Vanilla",
                       "White Chocolate"]),
]

# Composite headings described in the book's introduction.
ALIASES = {
    "Anise": ["fennel", "tarragon", "licorice", "liquorice", "pastis", "star anise", "anise"],
    "Bacon": ["ham"],
    "Cabbage": ["brussels sprouts"],
    "Prosciutto": ["cured ham", "parma ham"],
    "Eggplant": ["eggplant"],
    "Cilantro": ["cilantro"],
    "Rutabaga": ["rutabaga"],
    "Bell Pepper": ["bell pepper", "capsicum"],
    "Beet": ["beet"],
    "Chili": ["chili"],
    "Black Currant": ["black currant"],
    "Goat Cheese": ["goat cheese"],
}

# The book is the US edition. These are the British names shown to people. Ids
# are still made from the book's names, so shared links (`?have=eggplant`) keep working.
BRITISH = {
    "Eggplant": "Aubergine",
    "Cilantro": "Coriander Leaf",
    "Rutabaga": "Swede",
    "Bell Pepper": "Sweet Pepper",
    "Beet": "Beetroot",
    "Chili": "Chilli",
    "Black Currant": "Blackcurrant",
    "Goat Cheese": "Goat's Cheese",
    "Anise": "Aniseed",
    "Sulfurous": "Sulphurous",
}

# Known typos in the source text.
TYPOS = {"Coridander Seed": "Coriander Seed"}


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def main(src: str, dest: str) -> None:
    lines = open(src, encoding="utf-8").read().splitlines()
    for bad, good in TYPOS.items():
        lines = [l.replace(bad, good) for l in lines]

    names = [n for _, ns in FAMILIES for n in ns]
    assert len(names) == len(set(names)) == 99, len(names)
    alt = "|".join(re.escape(n) for n in sorted(names, key=len, reverse=True))
    heading = re.compile(rf"^\s{{10,}}({alt})\s*$")
    entry = re.compile(rf"^({alt}) & ({alt})(?![A-Za-z])")

    # Each family opens with a centred list of its flavours; check it against FAMILIES.
    blocks, last = [], -99
    for i, line in enumerate(lines):
        if m := heading.match(line):
            if i - last > 4:
                blocks.append([])
            blocks[-1].append(m.group(1))
            last = i
    if blocks != [ns for _, ns in FAMILIES]:
        raise SystemExit(f"family blocks differ from FAMILIES:\n{blocks}")

    # Sections run in book order, so an entry belongs either to the current
    # section or starts the next one; anything else is wrapped prose.
    idx = {n: i for i, n in enumerate(names)}
    current, edges, rejected = -1, set(), 0
    for line in lines:
        if not (m := entry.match(line)):
            continue
        a, b = m.groups()
        if idx[a] not in (current, current + 1) or a == b:
            rejected += 1
            continue
        current = idx[a]
        edges.add(tuple(sorted((slug(a), slug(b)))))
    if current != len(names) - 1:
        raise SystemExit(f"stopped at section {names[current]}")

    flavours = [
        {
            "id": slug(n),
            "name": BRITISH.get(n, n),
            "family": BRITISH.get(fam, fam),
            "aliases": ALIASES.get(n, []),
        }
        for fam, ns in FAMILIES for n in ns
    ]
    out = {
        "source": "The Flavour Thesaurus, Niki Segnit (2010)",
        "families": [BRITISH.get(f, f) for f, _ in FAMILIES],
        "flavours": flavours,
        "pairings": sorted([list(e) for e in edges]),
    }
    with open(dest, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print(f"{len(flavours)} flavours, {len(edges)} pairings, {rejected} rejected lines")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
