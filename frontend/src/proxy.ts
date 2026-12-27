import { NextResponse, type NextRequest } from "next/server";

import { isLocale, matchLocale } from "@/i18n/config";

/** Send visitors without a language in the address to the one their browser prefers. */
export function proxy(request: NextRequest): NextResponse | undefined {
  const { pathname } = request.nextUrl;
  if (isLocale(pathname.split("/")[1])) return undefined;
  const url = request.nextUrl.clone();
  url.pathname = `/${matchLocale(request.headers.get("accept-language"))}${pathname}`;
  return NextResponse.redirect(url);
}

export const config = { matcher: ["/((?!api|_next|.*\\..*).*)"] };
