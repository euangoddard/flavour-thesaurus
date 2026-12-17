import data from "~/data/pairings.json";

export type Flavour = {
  id: string;
  name: string;
  family: string;
  aliases: string[];
};

export type Suggestion = Flavour & {
  /** Ids of the chosen flavours this one pairs with, in the order they were chosen. */
  matches: string[];
};

export const FAMILIES: readonly string[] = data.families;
export const FLAVOURS: readonly Flavour[] = data.flavours;

const byId = new Map(FLAVOURS.map((f) => [f.id, f]));

const partners = new Map<string, Set<string>>(
  FLAVOURS.map((f) => [f.id, new Set<string>()]),
);
for (const [a, b] of data.pairings) {
  partners.get(a)!.add(b);
  partners.get(b)!.add(a);
}

const byWord = new Map<string, string>();
for (const f of FLAVOURS) {
  byWord.set(f.name.toLowerCase(), f.id);
  byWord.set(f.id, f.id);
  for (const a of f.aliases) byWord.set(a.toLowerCase(), f.id);
}

export const flavour = (id: string): Flavour | undefined => byId.get(id);

/** Finds a flavour from its name, id or an alias such as "aubergine". */
export const lookup = (text: string): Flavour | undefined => {
  const id = byWord.get(text.trim().toLowerCase().replace(/\s+/g, " "));
  return id ? byId.get(id) : undefined;
};

/** Reads `?have=a,b,c`, keeping known ids once each, in order. */
export const parseHave = (param: string | null): string[] => [
  ...new Set((param ?? "").split(",").filter((id) => byId.has(id))),
];

/**
 * Every flavour that pairs with at least one chosen flavour, those that pair
 * with the most chosen flavours first, then in the book's order.
 */
export const suggest = (have: readonly string[]): Suggestion[] =>
  FLAVOURS.filter((f) => !have.includes(f.id))
    .map((f) => ({
      ...f,
      matches: have.filter((h) => partners.get(f.id)!.has(h)),
    }))
    .filter((s) => s.matches.length > 0)
    .sort((a, b) => b.matches.length - a.matches.length);

export const pairsWith = (id: string): number => partners.get(id)?.size ?? 0;
