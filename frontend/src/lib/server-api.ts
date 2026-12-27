import "server-only";

import { cacheLife } from "next/cache";

import { ApiError, readJson } from "./api";
import type { Book, Recommendation } from "./books";

export function apiUrl(path: string): URL {
  return new URL(path, process.env.API_URL ?? "http://127.0.0.1:8000");
}

export type BookPage = { book: Book; similar: Recommendation[] };

/** A book with similar books, or `null` when the ISBN is unknown. */
export async function getBookPage(isbn: string): Promise<BookPage | null> {
  "use cache";
  cacheLife("hours");
  try {
    const [book, similar] = await Promise.all([
      fetch(apiUrl(`/api/v1/books/${encodeURIComponent(isbn)}`)).then(readJson<Book>),
      fetch(apiUrl("/api/v1/recommendations"), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ isbns: [isbn], limit: 12 }),
      }).then(readJson<Recommendation[]>),
    ]);
    return { book, similar };
  } catch (error) {
    if (error instanceof ApiError && error.status === 404) return null;
    throw error;
  }
}
