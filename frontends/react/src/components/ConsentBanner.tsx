// SPDX-License-Identifier: LicenseRef-BCL-1.1
// SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
import { useConsent } from "@/hooks/useConsent";
import { useT } from "@/i18n";
import { Button } from "@/components/ui/Button";

function ChoiceButton({ label, onClick }: { label: string; onClick: () => void }) {
  return (
    <Button type="button" variant="secondary" className="min-w-28" onClick={onClick}>
      {label}
    </Button>
  );
}

/** Shown while no valid choice is recorded (§16.2); both choices carry equal weight. */
export function ConsentBanner() {
  const { t } = useT();
  const { consent, choose } = useConsent();
  if (consent) return null;

  return (
    <section
      role="region"
      aria-label={t("consent.label")}
      data-testid="consent-banner"
      className="fixed inset-x-0 bottom-0 z-50 border-t border-navy/15 bg-white shadow-lg"
    >
      <div className="mx-auto flex max-w-6xl flex-col gap-3 px-6 py-4 sm:flex-row sm:items-center">
        <p className="flex-1 text-sm text-ink">
          {t("consent.text")}{" "}
          <a href="/privacy" className="font-semibold text-navy underline hover:text-signal">
            {t("consent.privacy")}
          </a>
        </p>
        <div className="flex gap-2">
          <ChoiceButton label={t("consent.accept")} onClick={() => choose("accepted")} />
          <ChoiceButton label={t("consent.refuse")} onClick={() => choose("refused")} />
        </div>
      </div>
    </section>
  );
}
