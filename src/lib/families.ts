/**
 * One wash colour per flavour family, picked for what the family tastes of and
 * kept in the soft Minicharts palette (https://april-zhu.com/minicharts). The
 * first sixteen are the first book's families; the rest are the second book's,
 * which follow them round the plate.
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
  "Caramel Roasted": "#cfa77a",
  Leguminous: "#bcae86",
  "Flower & Meadow": "#e8d68e",
  Prunus: "#c98f9f",
  "Dried Fruit": "#a98571",
  "Sour Fruity": "#d6dc8f",
  Cruciferous: "#a9bf8e",
  "Zesty Woody": "#e8b36a",
  "Sweet Starchy": "#e7c9a0",
  Animalic: "#d9b8a0",
  Allium: "#cfc6d9",
  "Nutty Milky": "#e2d4b8",
  "Light Green": "#c3dba3",
  Herbal: "#8fb89a",
  "Spicy Woody": "#b97d62",
  "Sweet Woody": "#d9a066",
  "Dark Green": "#7fa07f",
};

export const wash = (family: string): string => WASH[family] ?? "#f2e9d6";
