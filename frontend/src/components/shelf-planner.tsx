"use client";

import {
  keepPreviousData,
  useQueries,
  useQuery,
  useQueryClient,
} from "@tanstack/react-query";
import { usePathname, useSearchParams } from "next/navigation";

import type { Locale } from "@/i18n/config";
import type { Dictionary } from "@/i18n/dictionaries";
import { getBook, getPopular, getRecommendations } from "@/lib/api";
import { MAX_SHELF, parseShelf, shelfUrl, type Book } from "@/lib/books";

import { BookCard } from "./book-card";
import { BookSearch } from "./book-search";
import { Shelf } from "./shelf";

/** The shelf lives in the address bar, so every shelf can be shared or bookmarked. */
export function ShelfPlanner({ lang, t }: { lang: Locale; t: Dictionary }) {
  const pathname = usePathname();
  const client = useQueryClient();
  const isbns = parseShelf(useSearchParams().get("shelf"));

  const shelf = useQueries({
    queries: isbns.map((isbn) => ({
      queryKey: ["book", isbn],
      queryFn: ({ signal }: { signal: AbortSignal }) => getBook(isbn, signal),
    })),
  });
  const books = shelf.flatMap((query) => query.data ?? []);
  const known = books.map((book) => book.isbn);
  const shelfReady = shelf.every((query) => !query.isPending);
  const hasShelf = isbns.length > 0;

  const popular = useQuery({
    queryKey: ["popular"],
    queryFn: ({ signal }) => getPopular(signal),
    enabled: !hasShelf,
  });
  const recommendations = useQuery({
    queryKey: ["recommendations", known],
    queryFn: ({ signal }) => getRecommendations(known, signal),
    enabled: hasShelf && shelfReady && known.length > 0,
    placeholderData: keepPreviousData,
  });

  const save = (next: string[]) =>
    window.history.replaceState(null, "", shelfUrl(pathname, next));

  function add(book: Book) {
    if (isbns.includes(book.isbn) || isbns.length >= MAX_SHELF) return;
    client.setQueryData(["book", book.isbn], book);
    save([...isbns, book.isbn]);
  }

  const shelfFailed = hasShelf && shelfReady && known.length === 0;
  const active = hasShelf ? recommendations : popular;
  const failed = shelfFailed || active.isError;
  const cards = hasShelf
    ? (recommendations.data ?? []).map(({ book, because }) => ({
        book,
        note: known.length > 1 ? `${t.because} ${because.title}` : undefined,
      }))
    : (popular.data ?? []).map((book) => ({ book, note: undefined }));
  const visible = cards.filter(({ book }) => !isbns.includes(book.isbn));

  function retry() {
    if (shelfFailed) shelf.forEach((query) => void query.refetch());
    else void active.refetch();
  }

  return (
    <>
      <BookSearch t={t} disabled={isbns.length >= MAX_SHELF} onSelect={add} />
      <Shelf
        books={books}
        t={t}
        onRemove={(isbn) => save(isbns.filter((item) => item !== isbn))}
        onClear={() => save([])}
      />
      <section aria-labelledby="books-heading" className="mt-12">
        <h2 id="books-heading" className="mb-6 text-2xl font-bold">
          {hasShelf ? t.recommendations : t.popular}
        </h2>
        {failed ? (
          <div role="alert">
            <p>{t.failed}</p>
            <button
              type="button"
              onClick={retry}
              className="border-ink mt-3 rounded border-2 px-4 py-2 font-semibold"
            >
              {t.retry}
            </button>
          </div>
        ) : active.isPending ? (
          <p role="status">{t.loading}</p>
        ) : visible.length === 0 ? (
          <p>{t.noRecommendations}</p>
        ) : (
          <ul className="book-grid">
            {visible.map(({ book, note }) => (
              <li key={book.isbn}>
                <BookCard
                  book={book}
                  lang={lang}
                  note={note}
                  action={
                    <button
                      type="button"
                      onClick={() => add(book)}
                      disabled={isbns.length >= MAX_SHELF}
                      aria-label={`${t.add}: ${book.title}`}
                      className="border-ink hover:bg-ink hover:text-paper w-full rounded border-2 px-3 py-2 font-semibold disabled:opacity-50"
                    >
                      {t.add}
                    </button>
                  }
                />
              </li>
            ))}
          </ul>
        )}
      </section>
    </>
  );
}
