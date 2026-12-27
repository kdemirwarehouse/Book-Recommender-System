import { expect, test } from "vitest";

import { MAX_SHELF, parseShelf, shelfUrl, spine } from "./books";

test("parseShelf drops blanks and duplicates and limits the size", () => {
  expect(parseShelf(null)).toEqual([]);
  expect(parseShelf("a, b,,a")).toEqual(["a", "b"]);
  const many = Array.from({ length: 50 }, (_, i) => `b${i}`).join(",");
  expect(parseShelf(many)).toHaveLength(MAX_SHELF);
});

test("shelfUrl round-trips through parseShelf", () => {
  const url = new URL(shelfUrl("/tr", ["1", "x&y"]), "http://localhost");
  expect(parseShelf(url.searchParams.get("shelf"))).toEqual(["1", "x&y"]);
  expect(shelfUrl("/tr", [])).toBe("/tr");
});

test("spine is stable for a book", () => {
  expect(spine("0316666343")).toEqual(spine("0316666343"));
});
