# What goes with what

A Qwik v2 app that suggests flavours to add, from what's already in the cupboard.

Pairings come from _The Flavour Thesaurus_ by Niki Segnit (2010): 99 flavours in 16 families and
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
npm run dev          # http://localhost:5173
```

Before committing, run `npm run build.types && npm run lint`, or `npm run build` to do both and build too.

There is no deployment adapter yet: run `npm run qwik add` to pick one. The fonts (Young Serif, Gaegu and
DM Sans) load from Google Fonts at runtime.

## How it works

- `src/data/pairings.json`: flavours, families and pairings, made by `scripts/extract_pairings.py`.
  Don't edit it by hand: change the script and rebuild it.
- `src/lib/pairings.ts`: builds a map from each flavour to the flavours it pairs with, looks up names and
  aliases, and ranks suggestions (most cupboard matches first, ties in book order).
- `src/lib/families.ts`: the wash colour of each of the 16 families.
- `src/lib/foods.ts`: a small drawing of each flavour, as an SVG string in a 40×40 box, drawn by
  `src/components/food.tsx`.
- `src/lib/links.ts`: the URL for a cupboard, and helpers for the wording of the note line.
- `src/lib/classes.ts`: joins class names into a string, for SVG elements (see below).
- `src/components/plate.tsx`: the plate.
- `src/routes/index.tsx`: the chosen flavours live in the URL (`/?have=lamb,mint`), so `routeLoader$`
  works out the suggestions on the server and every page can be shared and works without JavaScript.
  The search box sends `?add=…`, which `onGet` turns into a flavour (aliases such as "aubergine" work).
- `src/routes/pantry/index.tsx`: every drawing, by family.

### Qwik and SVG

Two things go wrong in Qwik v2 inside an `<svg>`, so the plate avoids them:

- Don't use `<Link>` there. An SVG anchor's `href` is an `SVGAnimatedString`, which `<Link>` passes to
  `new URL()`, so clicking goes to `/[object SVGAnimatedString]/`. Use a plain `<a href>` that navigates
  through `useNavigate`, as the plate's slots do.
- Give SVG elements a class as a string (`classes(...)`), not an array: arrays weren't updated after a
  client-side navigation.

## Rebuild the data

This needs `pdftotext` (from poppler: `brew install poppler`) and a copy of the US edition of the book.

```sh
pdftotext -layout "The Flavour Thesaurus - Niki Segnit.pdf" /tmp/book.txt
python3 -I scripts/extract_pairings.py /tmp/book.txt src/data/pairings.json
```

The script stops if the book's family lists or section order don't match what it expects. It keeps an
"X & Y" line only when X is the current section's flavour or the next one, which throws out wrapped prose,
and it merges a few aliases (fennel and tarragon into Anise, for example) and fixes one typo in the book.
