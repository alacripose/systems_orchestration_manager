// Shared fixture mcData for T-HESPER-0048 edges. Real rows use the project's installed
// minecraft-data 1.20.1; these small crafted graphs cover the edge paths of RecipeIndex.
const itemList = [
  [0, "zero"], [1, "log"], [2, "plank"], [3, "stick"], [4, "table"], [5, "pick"],
  [6, "deep"], [7, "stone"], [8, "eight"], [9, "nine"], [10, "plankblock"],
  [20, "c20"], [21, "c21"], [22, "c22"], [23, "c23"], [24, "c24"], [25, "c25"], [26, "c26"],
  [30, "cyc30"], [31, "cyc31"], [32, "both32"], [33, "both33"]
];
const items = {};
const itemsByName = {};
for (const [id, name] of itemList) {
  items[id] = { id, name };
  itemsByName[name] = { id, name };
}
const blocksByName = {};
for (const [id, name] of [[100, "log"], [101, "plank"], [102, "table"], [103, "stone"], [108, "eight"]]) {
  blocksByName[name] = { id, name };
}
const recipes = {
  "0": [{ ingredients: [7], result: { count: 2 } }],
  "2": [
    { inShape: [[1]], result: { count: 4 } },
    { ingredients: [1, 1, null], result: {} },
    { inShape: [[1, 1, 1]], result: { count: 6 } },
    { inShape: [[1], [1], [1]], result: { count: 1 } },
    { ingredients: [1, 1, 1, 1, 1], result: { count: 1 } },
    { ingredients: [1, 1, 1, 1], result: { count: 1 } },
    { inShape: [[null]] },
    { ingredients: [] },
    { inShape: [[1, null, 1], [null, 1, null]], result: { count: 9 } }
  ],
  "4": [
    { inShape: [[2, 2, 2, 2]], result: { count: 1 } },
    { ingredients: [2, 2, 2, 2], result: { count: 1 } }
  ],
  "5": [{ inShape: [[2, 2, 2], [null, 3, null], [null, 3, null]], result: { count: 1 } }],
  "6": [{ ingredients: [2, 2], result: { count: 0 } }],
  "7": [{ ingredients: [3, 3, 3, 3, 3], result: {} }],
  "8": [{ ingredients: [7], result: { count: 1 } }],
  "20": [{ ingredients: [1], result: {} }],
  "21": [{ ingredients: [20], result: {} }],
  "22": [{ ingredients: [21], result: {} }],
  "23": [{ ingredients: [22], result: {} }],
  "24": [{ ingredients: [23], result: {} }],
  "25": [{ ingredients: [24], result: {} }],
  "26": [{ ingredients: [25], result: {} }],
  "30": [{ ingredients: [31], result: {} }],
  "31": [{ ingredients: [30], result: {} }],
  "32": [{ inShape: [[3]], ingredients: [7, 7, 7, 7, 7], result: {} }],
  "8x": [{ ingredients: [7, 7], result: { count: 2 } }],
  "9": [{ ingredients: [7], result: { count: 1 } }],
  "9x": [{ ingredients: [7, 7] }],
  "abc": [{ ingredients: [7], result: { count: 1 } }],
  "27": [{ ingredients: [], result: {} }]
};
export const fixtureMcData = {
  items,
  itemsByName,
  blocksByName,
  foodsArray: [{ id: 7 }, { id: 3 }, { id: 2 }],
  recipes
};
