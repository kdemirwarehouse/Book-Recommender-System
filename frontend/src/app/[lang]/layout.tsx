import type { Metadata } from "next";
import { Bricolage_Grotesque } from "next/font/google";
import Link from "next/link";
import { notFound } from "next/navigation";
import type { ReactNode } from "react";

import { Providers } from "@/components/providers";
import { isLocale, locales } from "@/i18n/config";
import { getDictionary } from "@/i18n/dictionaries";

import "../globals.css";

const bricolage = Bricolage_Grotesque({
  variable: "--font-bricolage",
  subsets: ["latin", "latin-ext"],
});

type Props = { children: ReactNode; params: Promise<{ lang: string }> };

export function generateStaticParams() {
  return locales.map((lang) => ({ lang }));
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { lang } = await params;
  if (!isLocale(lang)) return {};
  const { title, description } = getDictionary(lang);
  return { title: { default: title, template: "%s | Shelfmate" }, description };
}

export default async function RootLayout({ children, params }: Props) {
  const { lang } = await params;
  if (!isLocale(lang)) notFound();
  const t = getDictionary(lang);
  const other = lang === "tr" ? "en" : "tr";
  return (
    <html lang={lang} className={`${bricolage.variable} antialiased`}>
      <body className="mx-auto flex min-h-dvh max-w-6xl flex-col px-4 sm:px-8">
        <header className="flex items-center justify-between py-5">
          <Link href={`/${lang}`} className="text-xl font-bold">
            Shelfmate
          </Link>
          <Link
            href={`/${other}`}
            hrefLang={other}
            lang={other}
            className="py-2 underline underline-offset-4"
          >
            {t.language}
          </Link>
        </header>
        <main className="grow pb-16">
          <Providers>{children}</Providers>
        </main>
        <footer className="border-line text-muted flex flex-wrap justify-between gap-x-6 gap-y-2 border-t py-6 text-sm">
          <p>{t.dataNote}</p>
          <a
            href="https://github.com/kdemirwarehouse/Book-Recommender-System"
            className="underline underline-offset-4"
          >
            {t.source}
          </a>
        </footer>
      </body>
    </html>
  );
}
