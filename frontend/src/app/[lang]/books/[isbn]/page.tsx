import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Suspense } from "react";

import { BookCard } from "@/components/book-card";
import { BookCover } from "@/components/book-cover";
import { isLocale } from "@/i18n/config";
import { getDictionary } from "@/i18n/dictionaries";
import { shelfUrl } from "@/lib/books";
import { getBookPage } from "@/lib/server-api";

type Props = { params: Promise<{ lang: string; isbn: string }> };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const page = await getBookPage((await params).isbn);
  return page ? { title: `${page.book.title}, ${page.book.author}` } : {};
}

export default function BookPage({ params }: Props) {
  return (
    <Suspense>
      <BookDetails params={params} />
    </Suspense>
  );
}

async function BookDetails({ params }: Props) {
  const { lang, isbn } = await params;
  if (!isLocale(lang)) notFound();
  const page = await getBookPage(isbn);
  if (!page) notFound();
  const t = getDictionary(lang);
  const { book, similar } = page;
  const facts = [book.publisher, book.year].filter(Boolean).join(", ");
  return (
    <>
      <div className="flex flex-col gap-8 pt-6 pb-14 sm:flex-row sm:items-end">
        <div className="w-44 shrink-0">
          <BookCover book={book} />
        </div>
        <div>
          <h1 className="text-3xl leading-tight font-bold text-balance sm:text-4xl">
            {book.title}
          </h1>
          <p className="mt-2 text-xl">{book.author}</p>
          <p className="text-muted mt-2">{facts}</p>
          <p className="text-muted">
            {book.readers.toLocaleString(lang)} {t.readers}
          </p>
          <Link
            href={shelfUrl(`/${lang}`, [book.isbn])}
            className="bg-accent text-on-accent mt-6 inline-block rounded px-5 py-3 font-semibold"
          >
            {t.startShelf}
          </Link>
        </div>
      </div>
      <h2 className="mb-6 text-2xl font-bold">{t.similar}</h2>
      <ul className="book-grid">
        {similar.map(({ book: other }) => (
          <li key={other.isbn}>
            <BookCard book={other} lang={lang} />
          </li>
        ))}
      </ul>
    </>
  );
}
