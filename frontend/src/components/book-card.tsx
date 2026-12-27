import Link from "next/link";
import type { ReactNode } from "react";

import type { Locale } from "@/i18n/config";
import type { Book } from "@/lib/books";

import { BookCover } from "./book-cover";

type Props = { book: Book; lang: Locale; note?: string; action?: ReactNode };

export function BookCard({ book, lang, note, action }: Props) {
  return (
    <article className="flex h-full flex-col">
      <Link
        href={`/${lang}/books/${encodeURIComponent(book.isbn)}`}
        className="group block"
      >
        <BookCover book={book} />
        <h3 className="mt-3 line-clamp-3 leading-snug font-semibold group-hover:underline">
          {book.title}
        </h3>
      </Link>
      <p className="text-muted mt-1 text-sm">{book.author}</p>
      {note && <p className="mt-2 line-clamp-2 text-sm">{note}</p>}
      {action && <div className="mt-auto pt-3">{action}</div>}
    </article>
  );
}
