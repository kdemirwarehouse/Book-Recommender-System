import type { Book, Recommendation } from "./books";

export class ApiError extends Error {
  constructor(readonly status: number) {
    super(`API request failed with status ${status}`);
    this.name = "ApiError";
  }
}

export async function readJson<T>(response: Response): Promise<T> {
  if (!response.ok) throw new ApiError(response.status);
  return (await response.json()) as T;
}

export async function searchBooks(query: string, signal?: AbortSignal): Promise<Book[]> {
  const params = new URLSearchParams({ q: query, limit: "8" });
  return readJson(await fetch(`/api/v1/books?${params}`, { signal }));
}

export async function getPopular(signal?: AbortSignal): Promise<Book[]> {
  return readJson(await fetch("/api/v1/books/popular?limit=12", { signal }));
}

export async function getBook(isbn: string, signal?: AbortSignal): Promise<Book> {
  return readJson(await fetch(`/api/v1/books/${encodeURIComponent(isbn)}`, { signal }));
}

export async function getRecommendations(
  isbns: string[],
  signal?: AbortSignal,
): Promise<Recommendation[]> {
  const response = await fetch("/api/v1/recommendations", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ isbns, limit: 18 }),
    signal,
  });
  return readJson(response);
}
