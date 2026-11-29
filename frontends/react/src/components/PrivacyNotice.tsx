// SPDX-License-Identifier: LicenseRef-BCL-1.1
// SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import { useT, type MessageKey } from "@/i18n";

const KEYS: [string, MessageKey][] = [
  ["rd.consent", "privacy.consentKey"],
  ["rd.lang", "privacy.langKey"],
  ["rd.usage", "privacy.usageKey"],
];

/** The /privacy page (docs/INVARIANTS.md §16.5). */
export function PrivacyNotice() {
  const { t } = useT();
  return (
    <Card data-testid="privacy-notice">
      <CardHeader>
        <CardTitle>{t("privacy.title")}</CardTitle>
      </CardHeader>
      <CardContent className="flex flex-col gap-3 text-sm leading-relaxed text-ink">
        <p>{t("privacy.intro")}</p>
        <ul className="flex list-disc flex-col gap-1.5 pl-5">
          {KEYS.map(([name, key]) => (
            <li key={name}>
              <code className="font-mono font-semibold text-navy">{name}</code> — {t(key)}
            </li>
          ))}
        </ul>
        <p>{t("privacy.local")}</p>
        <p>{t("privacy.uploads")}</p>
        <a href="/" className="font-semibold text-navy underline hover:text-signal">
          {t("privacy.back")}
        </a>
      </CardContent>
    </Card>
  );
}
