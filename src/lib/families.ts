/**
 * One wash colour per flavour family, picked for what the family tastes of and
 * kept in the soft Minicharts palette (https://april-zhu.com/minicharts).
 */
const WASH: Record<string, string> = {
  Roasted: "#bd9963",
  Meaty: "#de9a89",
  Cheesy: "#e3c999",
  Earthy: "#b3a08a",
  Mustardy: "#cdb456",
  Sulphurous: "#d9d2a6",
  Marine: "#96adc7",
  "Brine & Salt": "#c7cbcd",
  "Green & Grassy": "#a0cab4",
  Spicy: "#d4936b",
  Woodland: "#9aad7b",
  "Fresh Fruity": "#e2b7c2",
  "Creamy Fruity": "#f0d8a8",
  Citrusy: "#f0c75e",
  "Berry & Bush": "#9fa6c9",
  "Floral Fruity": "#b797ad",
};

export const wash = (family: string): string => WASH[family] ?? "#f2e9d6";
