// SPDX-License-Identifier: LicenseRef-BCL-1.1
// SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
import { useEffect } from "react";
import { Button } from "@/components/ui/Button";
import { NEWSLETTER_SIGNUP_URL } from "@/config";
import { useT } from "@/i18n";

/** The newsletter ask (docs/INVARIANTS.md §16.4): every way out of it calls `download`. */
export function NewsletterAsk({ download }: { download: () => void }) {
  const { t } = useT();

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") download();
    };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [download]);

  function subscribe() {
    window.open(NEWSLETTER_SIGNUP_URL, "_blank", "noopener,noreferrer");
    download();
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-navy/40 px-4">
      <div
        role="dialog"
        aria-modal="true"
        aria-labelledby="newsletter-ask-title"
        data-testid="newsletter-ask"
        className="relative w-full max-w-md rounded-lg bg-white p-6 shadow-xl"
      >
        <button
          type="button"
          aria-label={t("ask.close")}
          onClick={download}
          className="absolute right-3 top-2 text-xl text-muted hover:text-navy"
        >
          ×
        </button>
        <h2 id="newsletter-ask-title" className="pr-6 text-base font-bold text-navy">
          {t("ask.title")}
        </h2>
        <p className="mt-2 text-sm text-ink">{t("ask.text")}</p>
        <div className="mt-5 flex justify-end gap-2">
          <Button type="button" variant="outline" onClick={download}>
            {t("ask.decline")}
          </Button>
          <Button type="button" onClick={subscribe} autoFocus>
            {t("ask.subscribe")}
          </Button>
        </div>
      </div>
    </div>
  );
}
