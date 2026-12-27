"use client";

import Image from "next/image";
import { useState } from "react";

import { coverUrl, spine, type Book } from "@/lib/books";

/** Printed cover, with a plain typographic cover underneath when no photo exists. */
export function BookCover({ book }: { book: Book }) {
  const [hasPhoto, setHasPhoto] = useState(false);

  // The image host answers with a 1x1 pixel instead of an error for unknown covers.
  const check = (image: HTMLImageElement) => setHasPhoto(image.naturalWidth > 1);

  return (
    <div
      className="relative aspect-5/8 overflow-hidden rounded-sm text-white shadow-md"
      style={{ background: spine(book.isbn).color }}
    >
      <div aria-hidden className="flex h-full flex-col justify-between p-3">
        <span className="line-clamp-6 leading-snug font-bold wrap-break-word">
          {book.title}
        </span>
        <span className="line-clamp-2 text-sm">{book.author}</span>
      </div>
      <Image
        src={coverUrl(book.isbn)}
        alt=""
        fill
        unoptimized
        className={`object-cover ${hasPhoto ? "" : "opacity-0"}`}
        ref={(image) => {
          if (image?.complete) check(image);
        }}
        onLoad={(event) => check(event.currentTarget)}
      />
    </div>
  );
}
