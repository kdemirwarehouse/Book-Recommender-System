import type { components } from "./api-schema";

export type Book = components["schemas"]["BookOut"];
export type Recommendation = components["schemas"]["RecommendationOut"];

export const MAX_SHELF = 20;

/** Read the shelf from a `?shelf=isbn,isbn` value, without blanks or duplicates. */
export function parseShelf(value: string | null): string[] {
  const isbns = (value ?? "").split(",").map((isbn) => isbn.trim());
  return [...new Set(isbns.filter(Boolean))].slice(0, MAX_SHELF);
}

export function shelfUrl(pathname: string, isbns: string[]): string {
  return isbns.length
    ? `${pathname}?shelf=${isbns.map(encodeURIComponent).join(",")}`
    : pathname;
}

export function coverUrl(isbn: string): string {
  return `https://m.media-amazon.com/images/P/${encodeURIComponent(isbn)}.01.LZZZZZZZ.jpg`;
}

const SPINES = 6;

/** Stable colour and size for a book, so that it looks the same everywhere. */
export function spine(isbn: string): { color: string; height: number } {
  let hash = 0;
  for (const char of isbn) hash = (hash * 31 + char.charCodeAt(0)) >>> 0;
  return { color: `var(--spine-${(hash % SPINES) + 1})`, height: 78 + (hash % 5) * 5 };
}
