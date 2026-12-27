"use client";

import Link from "next/link";
import { useParams } from "next/navigation";

import { defaultLocale, isLocale } from "@/i18n/config";
import { getDictionary } from "@/i18n/dictionaries";

export default function BookNotFound() {
  const { lang } = useParams<{ lang: string }>();
  const locale = isLocale(lang) ? lang : defaultLocale;
  const t = getDictionary(locale);
  return (
    <div className="py-16">
      <h1 className="text-3xl font-bold">{t.notFound}</h1>
      <Link
        href={`/${locale}`}
        className="mt-4 inline-block underline underline-offset-4"
      >
        {t.back}
      </Link>
    </div>
  );
}
