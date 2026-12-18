"""Extract flavour pairings (X & Y headings) from The Flavour Thesaurus and
The Flavour Thesaurus: More Flavours.

Usage:
  pdftotext -layout "The Flavour Thesaurus - Niki Segnit.pdf" /tmp/book.txt
  pdftotext -layout "More flavours.pdf" /tmp/more.txt
  python3 -I scripts/extract_pairings.py /tmp/book.txt /tmp/more.txt src/data/pairings.json

Only flavour names, families and pairings are kept; all prose is discarded.
"""
import json
import re
import sys

# The first book (US edition), in book order.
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

# The second book (UK edition), in book order. Its family headings are pictures,
# not text, so the families are checked against the contents page instead.
MORE = [
    ("Caramel Roasted", ["Miso", "Wholegrain Rice", "Rye", "Barley", "Coffee", "Chocolate"]),
    ("Leguminous", ["Black Bean", "Kidney Bean", "White Bean", "Lentil"]),
    ("Flower & Meadow", ["Buckwheat", "Oat", "Corn", "Honey"]),
    ("Floral Fruity", ["Tomato", "Pomegranate", "Cranberry", "Gooseberry", "Lychee", "Elderflower"]),
    ("Prunus", ["Elderberry", "Plum", "Almond"]),
    ("Dried Fruit", ["Prune", "Raisin", "Tamarind", "Date"]),
    ("Creamy Fruity", ["Vanilla", "Sweet Potato", "Coconut", "Banana"]),
    ("Sour Fruity", ["Quince", "Apple", "Yogurt", "Sorrel", "Lemon", "Lime", "Yuzu", "Orange",
                     "Passionfruit"]),
    ("Cruciferous", ["Papaya", "Turnip", "Radish", "Kale", "Cauliflower", "Mustard"]),
    ("Zesty Woody", ["Turmeric", "Ginger", "Carrot"]),
    ("Sweet Starchy", ["Jerusalem Artichoke", "Potato", "Dried Pea", "Chickpea"]),
    ("Animalic", ["Egg", "Broad Bean", "Cheese"]),
    ("Allium", ["Garlic", "Leek", "Chive"]),
    ("Nutty Milky", ["Chicory", "Lettuce", "Tofu", "Mushroom", "Sesame", "Poppy Seed", "Cashew"]),
    ("Light Green", ["Pistachio", "Avocado", "Chilli", "Parsley", "Fennel"]),
    ("Herbal", ["Caraway", "Mint", "Oregano", "Nigella Seed"]),
    ("Spicy Woody", ["Cumin", "Cinnamon", "Allspice", "Bay Leaf", "Peppercorn"]),
    ("Sweet Woody", ["Pine Nut", "Pecan", "Maple Syrup"]),
    ("Dark Green", ["Fenugreek", "Green Bean", "Okra", "Aubergine", "Courgette", "Spinach", "Green Tea",
                    "Seaweed", "Samphire"]),
]

# Second-book flavours that are already in the first book under another name.
# Any other second-book flavour with a first-book name is the same flavour.
# Those keep their first-book id and family, and gain the second book's pairings.
SAME = {"Aubergine": "Eggplant", "Chilli": "Chili", "Fennel": "Anise"}

# Composite headings described in the first book's introduction, other spellings,
# and other names for the second book's flavours.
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
    "Wholegrain Rice": ["brown rice"],
    "White Bean": ["cannellini bean", "haricot bean"],
    "Corn": ["sweetcorn", "maize"],
    "Yogurt": ["yoghurt"],
    "Passionfruit": ["passion fruit"],
    "Jerusalem Artichoke": ["sunchoke"],
    "Dried Pea": ["split pea"],
    "Chickpea": ["garbanzo bean"],
    "Broad Bean": ["fava bean"],
    "Chicory": ["endive"],
    "Nigella Seed": ["black onion seed", "kalonji"],
    "Peppercorn": ["black pepper"],
    "Green Bean": ["french bean", "string bean"],
    "Courgette": ["zucchini"],
    "Green Tea": ["matcha"],
}

# The first book is the US edition. These are the British names shown to people. Ids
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

# Known typos in the first book's text.
TYPOS = {"Coridander Seed": "Coriander Seed"}


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def letters(text: str) -> str:
    """A name with only its letters, lowercased: the second book's text sometimes
    has headings in capitals or letter-spaced ("S E S Am E")."""
    return re.sub(r"[^a-z]", "", text.lower())


def first_book(src: str) -> set[tuple[str, str]]:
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
        raise SystemExit(f"first book: family blocks differ from FAMILIES:\n{blocks}")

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
        edges.add((a, b))
    if current != len(names) - 1:
        raise SystemExit(f"first book: stopped at section {names[current]}")
    print(f"first book: {len(names)} flavours, {len(edges)} entries, {rejected} rejected lines")
    return edges


def second_book(src: str) -> set[tuple[str, str]]:
    lines = open(src, encoding="utf-8").read().splitlines()
    names = [n for _, ns in MORE for n in ns]
    assert len(names) == len(set(names)) == 92, len(names)
    byletters = {letters(n): n for n in names}
    # Entries end in a colon: "Miso & Barley: …".
    entry = re.compile(r"^\s*([A-Za-z][A-Za-z ]{1,40}?) & ([A-Za-z][A-Za-z ]{1,40}?):")
    folio = re.compile(r"^\s*(\d{1,3})\s*$")
    end = next(i for i, l in enumerate(lines) if l.strip() == "BIBLIOGRAPHY")

    # The contents page gives the page each family starts on.
    starts = {}
    for line in lines[:200]:
        # pdftotext leaves a backspace after each name.
        if m := re.match(r"^(\S.*?)[\s\x08]{2,}(\d+)\s*$", line):
            starts[m.group(1)] = int(m.group(2))
    if [f for f in starts if f in dict(MORE)] != [f for f, _ in MORE]:
        raise SystemExit(f"second book: contents differ from MORE:\n{list(starts)}")

    # Sections run in book order, as in the first book. Page numbers sit at the
    # foot of each page, so text after page n's number is on page n + 1.
    idx = {n: i for i, n in enumerate(names)}
    current, page, edges, rejected = -1, 0, set(), 0
    first_page = {}
    for line in lines[:end]:
        if m := folio.match(line):
            page = int(m.group(1))
            continue
        if not (m := entry.match(line)):
            continue
        a, b = (byletters.get(letters(x)) for x in m.groups())
        if a is None or b is None or idx[a] not in (current, current + 1) or a == b:
            rejected += 1
            continue
        current = idx[a]
        first_page.setdefault(a, page + 1)
        edges.add((a, b))
    if current != len(names) - 1:
        raise SystemExit(f"second book: stopped at section {names[current]}")

    # Each family's sections start on or after its page and before the next family's.
    bounds = [starts[f] for f, _ in MORE] + [starts["Bibliography"]]
    for i, (fam, ns) in enumerate(MORE):
        wrong = [n for n in ns if not bounds[i] <= first_page[n] < bounds[i + 1]]
        if wrong:
            raise SystemExit(f"second book: {wrong} are not within {fam}'s pages")
    print(f"second book: {len(names)} flavours, {len(edges)} entries, {rejected} rejected lines")
    return edges


def main(book: str, more: str, dest: str) -> None:
    one, two = first_book(book), second_book(more)

    # The first book's families and flavours, in its order; then the second book's
    # new flavours, in its order, joining a first-book family of the same name.
    order = {fam: list(ns) for fam, ns in FAMILIES}
    family = {n: fam for fam, ns in FAMILIES for n in ns}
    canon = {}
    for fam, ns in MORE:
        for n in ns:
            canon[n] = SAME.get(n, n)
            if canon[n] not in family:
                order.setdefault(fam, []).append(n)
                family[n] = fam
    assert len({slug(n) for n in family}) == len(family)

    edges = {tuple(sorted((slug(a), slug(b)))) for a, b in one}
    edges |= {tuple(sorted((slug(canon[a]), slug(canon[b])))) for a, b in two}
    shared = [n for n in canon if canon[n] in dict.fromkeys(n for _, ns in FAMILIES for n in ns)]

    flavours = [
        {
            "id": slug(n),
            "name": BRITISH.get(n, n),
            "family": BRITISH.get(fam, fam),
            "aliases": ALIASES.get(n, []),
        }
        for fam, ns in order.items() for n in ns
    ]
    out = {
        "source": "The Flavour Thesaurus (2010) and The Flavour Thesaurus: More Flavours (2023), Niki Segnit",
        "families": [BRITISH.get(f, f) for f in order],
        "flavours": flavours,
        "pairings": sorted([list(e) for e in edges]),
    }
    with open(dest, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print(
        f"{len(flavours)} flavours ({len(shared)} in both books) in {len(order)} families, "
        f"{len(edges)} pairings"
    )


if __name__ == "__main__":
    main(*sys.argv[1:4])
