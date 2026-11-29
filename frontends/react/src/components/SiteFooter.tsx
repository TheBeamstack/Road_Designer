// SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
// SPDX-License-Identifier: LicenseRef-BCL-1.1

/**
 * Persistent attribution footer.
 *
 * Satisfies LICENSE Section 3.7(b): a legible "Powered by Beamstack" credit,
 * linked to https://beam-stack.com, sitting where a user looks for credits
 * (a persistent application footer). Rendered once, at the bottom of the app
 * layout (see App.tsx).
 *
 * Uses the real Beamstack brand kit (beamstack-licensing/brand/, mirrored at
 * the repo-root brand/ and src/assets/beamstack-mark-full.svg) — the
 * on-white full mark, standalone SVG with explicit hex fills (no
 * currentColor / CSS custom properties, per the kit's own file contract).
 * Minimum size per the kit is 40px; rendered here at 44px.
 */
import beamstackMarkUrl from "@/assets/beamstack-mark-full.svg";
import { useT } from "@/i18n";

const BEAMSTACK_URL = "https://beam-stack.com";

export function SiteFooter() {
  const { t } = useT();
  return (
    <footer className="border-t border-navy/10 bg-white">
      <div className="mx-auto max-w-6xl px-6 py-6">
        <div
          dir="rtl"
          className="mx-auto max-w-md border-r-2 border-signal/50 pr-3 text-right"
          aria-label={t("footer.verseLabel")}
        >
          <div lang="ar" className="font-display text-base text-ink">{t("footer.verseArabic")}</div>
          <div dir="ltr" className="mt-1 text-xs text-muted">
            {t("footer.verseTranslation")}
          </div>
        </div>

        <div className="mt-6 flex flex-col items-center justify-between gap-3 border-t border-navy/10 pt-5 sm:flex-row">
          <a
            href={BEAMSTACK_URL}
            target="_blank"
            rel="noopener noreferrer"
            aria-label={t("footer.poweredByLabel")}
            className="group inline-flex items-center gap-2.5 rounded-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-signal focus-visible:ring-offset-2"
          >
            <img src={beamstackMarkUrl} alt="" className="h-11 w-11" />
            <span className="flex flex-col leading-tight">
              <span className="text-xs text-muted">{t("footer.poweredBy")}</span>
              <span className="font-display text-lg font-bold text-navy group-hover:text-signal">
                {t("footer.beamstack")}
              </span>
            </span>
          </a>
          <a href="/privacy" className="text-xs font-semibold text-navy underline hover:text-signal">
            {t("footer.privacy")}
          </a>
          <span className="font-mono text-xs text-muted">
            {t("footer.version", { version: __APP_VERSION__ })}
          </span>
        </div>
      </div>
    </footer>
  );
}
