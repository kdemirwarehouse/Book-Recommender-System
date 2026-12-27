import { expect, test } from "vitest";

import { matchLocale } from "./config";

test.each([
  ["en-US,en;q=0.9,tr;q=0.8", "en"],
  ["de-DE,tr;q=0.4,en;q=0.7", "en"],
  ["tr-TR", "tr"],
  ["fr", "tr"],
  [null, "tr"],
])("matchLocale(%s) is %s", (header, expected) => {
  expect(matchLocale(header)).toBe(expected);
});
