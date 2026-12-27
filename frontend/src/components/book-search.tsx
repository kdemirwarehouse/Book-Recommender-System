"use client";

import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { useId, useState, type KeyboardEvent } from "react";

import type { Dictionary } from "@/i18n/dictionaries";
import { searchBooks } from "@/lib/api";
import type { Book } from "@/lib/books";

import { useDebounced } from "./use-debounced";

type Props = { t: Dictionary; disabled: boolean; onSelect: (book: Book) => void };

/** Search field with suggestions, following the ARIA combobox pattern. */
export function BookSearch({ t, disabled, onSelect }: Props) {
  const id = useId();
  const [text, setText] = useState("");
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState(-1);
  const query = useDebounced(text.trim(), 200);
  const { data, isError } = useQuery({
    queryKey: ["search", query],
    queryFn: ({ signal }) => searchBooks(query, signal),
    enabled: query.length > 0,
    placeholderData: keepPreviousData,
  });

  const books = text.trim() && !isError ? (data ?? []) : [];
  const showList = open && books.length > 0;
  const settled = text.trim() !== "" && text.trim() === query;
  let message = "";
  if (open && settled && isError) message = t.searchFailed;
  else if (open && settled && data?.length === 0) message = t.noResults;

  function choose(book: Book) {
    onSelect(book);
    setText("");
    setOpen(false);
    setActive(-1);
  }

  function handleKey(event: KeyboardEvent) {
    if (event.key === "Escape") setOpen(false);
    if (!showList) return;
    if (event.key === "ArrowDown" || event.key === "ArrowUp") {
      event.preventDefault();
      const step = event.key === "ArrowDown" ? 1 : -1;
      const from = active < 0 && step < 0 ? 0 : active;
      setActive((from + step + books.length) % books.length);
    } else if (event.key === "Enter") {
      event.preventDefault();
      choose(books[Math.max(active, 0)]);
    }
  }

  return (
    <div className="relative max-w-2xl">
      <label htmlFor={id} className="mb-2 block font-semibold">
        {t.searchLabel}
      </label>
      <input
        id={id}
        type="text"
        role="combobox"
        autoComplete="off"
        aria-autocomplete="list"
        aria-expanded={showList}
        aria-controls={`${id}-list`}
        aria-activedescendant={showList && active >= 0 ? `${id}-${active}` : undefined}
        disabled={disabled}
        placeholder={t.searchPlaceholder}
        value={text}
        onChange={(event) => {
          setText(event.target.value);
          setOpen(true);
          setActive(-1);
        }}
        onFocus={() => setOpen(true)}
        onBlur={() => setOpen(false)}
        onKeyDown={handleKey}
        className="border-ink bg-surface placeholder:text-muted w-full rounded border-2 px-4 py-3 text-lg disabled:opacity-60"
      />
      <ul
        id={`${id}-list`}
        role="listbox"
        aria-label={t.searchLabel}
        hidden={!showList}
        className="border-line bg-surface absolute z-10 mt-1 w-full overflow-hidden rounded border shadow-lg"
      >
        {books.map((book, index) => (
          <li
            key={book.isbn}
            id={`${id}-${index}`}
            role="option"
            aria-selected={index === active}
            // Keep focus in the field, so that blur does not close the list first.
            onMouseDown={(event) => event.preventDefault()}
            onClick={() => choose(book)}
            onMouseEnter={() => setActive(index)}
            className="aria-selected:bg-paper cursor-pointer px-4 py-2.5"
          >
            <span className="font-semibold">{book.title}</span>{" "}
            <span className="text-muted">{book.author}</span>
          </li>
        ))}
      </ul>
      <p role="status" className="mt-2 min-h-6">
        {message}
      </p>
    </div>
  );
}
