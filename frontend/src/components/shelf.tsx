"use client";

import { useState } from "react";

import type { Dictionary } from "@/i18n/dictionaries";
import { MAX_SHELF, spine, type Book } from "@/lib/books";

type Props = {
  books: Book[];
  t: Dictionary;
  onRemove: (isbn: string) => void;
  onClear: () => void;
};

export function Shelf({ books, t, onRemove, onClear }: Props) {
  const [copied, setCopied] = useState(false);

  async function copyLink() {
    await navigator.clipboard.writeText(window.location.href);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  }

  return (
    <section aria-labelledby="shelf-heading" className="mt-2">
      <div className="flex min-h-11 flex-wrap items-center justify-between gap-x-6">
        <h2 id="shelf-heading" className="text-2xl font-bold">
          {t.shelf}
        </h2>
        {books.length > 0 && (
          <div className="flex gap-5">
            <button
              type="button"
              onClick={copyLink}
              className="py-2 underline underline-offset-4"
            >
              {copied ? t.copied : t.copy}
            </button>
            <button
              type="button"
              onClick={onClear}
              className="py-2 underline underline-offset-4"
            >
              {t.clear}
            </button>
          </div>
        )}
      </div>
      <div className="border-board mt-3 overflow-x-auto border-b-12">
        {books.length === 0 ? (
          <p className="text-muted flex h-24 items-end pb-4 text-lg">{t.emptyShelf}</p>
        ) : (
          <ul className="flex h-52 items-end gap-0.5 pt-2">
            {books.map((book) => {
              const { color, height } = spine(book.isbn);
              return (
                <li key={book.isbn} style={{ height: `${height}%` }}>
                  <button
                    type="button"
                    onClick={() => onRemove(book.isbn)}
                    aria-label={`${t.remove}: ${book.title}`}
                    title={`${t.remove}: ${book.title}`}
                    style={{ background: color }}
                    className="spine group flex h-full w-12 items-center justify-center rounded-t-sm py-3 text-white -outline-offset-4 focus-visible:outline-white"
                  >
                    <span className="spine-text max-h-full truncate font-semibold group-hover:line-through">
                      {book.title}
                    </span>
                  </button>
                </li>
              );
            })}
          </ul>
        )}
      </div>
      {books.length >= MAX_SHELF && <p className="mt-3">{t.shelfFull}</p>}
    </section>
  );
}
