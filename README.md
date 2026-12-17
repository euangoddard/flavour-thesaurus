# What goes with what

A Qwik v2 app that suggests flavours to add, from what's already in the cupboard.

Pairings come from *The Flavour Thesaurus* by Niki Segnit (2010): 99 flavours in 16 families and
1,089 pairings. Only the flavour names, their families and which ones pair are kept. The book's
prose is not, and neither the PDF nor its extracted text belong in this repository.

The look is inspired by [Minicharts](https://april-zhu.com/minicharts) by April Zhu (MIT): a desk,
paper sheets with a fine ink edge, serif names, handwritten notes and one red pen.

## What's on the page

- **The cupboard**: what you have, drawn on a shelf. Add by name (aliases such as "aubergine" work) or browse.
- **The plate**: the 99 flavours round a plate whose rim is painted in the 16 families, each flavour taking
  an equal slice. Strings join each cupboard flavour to what it goes with; a dot's area is how many cupboard
  flavours it goes with, and the red pen rings those that go with all of them. Touch anything to light up its
  strings and read about it in the note line.
- **What to add**: the same suggestions as tags, those that go with everything first.
- **`/pantry`**: all 99 flavours, drawn, by family.

The drawings (`src/lib/foods.ts`) and the plate are original, made for this app.

## Run it

```sh
npm install
npm run dev
```

## How it works

- `src/data/pairings.json`: flavours, families and pairings, made by `scripts/extract_pairings.py`.
- `src/lib/foods.ts`: a small drawing of each flavour, as SVG.
- `src/components/plate.tsx`: the plate.
- `src/lib/pairings.ts`: builds a map from each flavour to the flavours it pairs with, and ranks suggestions.
- `src/routes/index.tsx`: the chosen flavours live in the URL (`/?have=lamb,mint`), so `routeLoader$`
  works out the suggestions on the server and every page can be shared and works without JavaScript.
  The search box sends `?add=…`, which `onGet` turns into a flavour (aliases such as "aubergine" work).

## Rebuild the data

```sh
pdftotext -layout "The Flavour Thesaurus - Niki Segnit.pdf" /tmp/book.txt
python3 -I scripts/extract_pairings.py /tmp/book.txt src/data/pairings.json
```

The script stops if the book's family lists or section order don't match what it expects.
