import { notFound } from "next/navigation";
import { Suspense } from "react";

import { ShelfPlanner } from "@/components/shelf-planner";
import { isLocale } from "@/i18n/config";
import { getDictionary } from "@/i18n/dictionaries";

export default async function HomePage({
  params,
}: {
  params: Promise<{ lang: string }>;
}) {
  const { lang } = await params;
  if (!isLocale(lang)) notFound();
  const t = getDictionary(lang);
  return (
    <>
      <div className="pt-4 pb-6 sm:pt-6">
        <h1 className="text-4xl leading-tight font-bold text-balance sm:text-[2.75rem]">
          {t.headline}
        </h1>
        <p className="text-muted mt-3 text-lg">{t.intro}</p>
      </div>
      <Suspense fallback={<p role="status">{t.loading}</p>}>
        <ShelfPlanner lang={lang} t={t} />
      </Suspense>
    </>
  );
}
