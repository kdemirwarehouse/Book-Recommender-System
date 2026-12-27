import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, test, vi } from "vitest";

import { getDictionary } from "@/i18n/dictionaries";
import type { Book } from "@/lib/books";

import { BookSearch } from "./book-search";
import { Providers } from "./providers";

const t = getDictionary("en");
const books: Book[] = ["Dune", "Dune Messiah"].map((title, i) => ({
  isbn: `${i}`,
  title,
  author: "Frank Herbert",
  year: 1965,
  publisher: "Ace",
  readers: 10,
}));

function setup(response: () => Response) {
  const onSelect = vi.fn();
  vi.stubGlobal(
    "fetch",
    vi.fn(async () => response()),
  );
  render(
    <Providers>
      <BookSearch t={t} disabled={false} onSelect={onSelect} />
    </Providers>,
  );
  return { onSelect, input: screen.getByRole("combobox"), user: userEvent.setup() };
}

test("a book can be chosen with the keyboard", async () => {
  const { onSelect, input, user } = setup(() => Response.json(books));
  await user.type(input, "dune");
  expect(await screen.findAllByRole("option")).toHaveLength(2);
  await user.keyboard("{ArrowDown}{ArrowDown}{Enter}");
  expect(onSelect).toHaveBeenCalledWith(books[1]);
  expect(input).toHaveValue("");
});

test("a book can be chosen with the mouse", async () => {
  const { onSelect, input, user } = setup(() => Response.json(books));
  await user.type(input, "dune");
  await user.click(await screen.findByRole("option", { name: /Messiah/ }));
  expect(onSelect).toHaveBeenCalledWith(books[1]);
});

test("no match is announced", async () => {
  const { input, user } = setup(() => Response.json([]));
  await user.type(input, "zzz");
  expect(await screen.findByText(t.noResults)).toBeInTheDocument();
});
