import { useT, type Lang } from "@/i18n";
import { cn } from "@/lib/cn";

const LANGS: Lang[] = ["en", "fr"];

export function Header() {
  const { t, lang, setLang } = useT();
  return (
    <header className="border-b border-navy/10 bg-white">
      <div className="mx-auto max-w-6xl px-6 py-7">
        <div className="flex items-start justify-between gap-4">
          <div className="flex items-baseline gap-3">
            <h1 className="font-display text-4xl font-bold tracking-tight text-navy sm:text-5xl">
              {t("header.title")}
            </h1>
            <span className="font-mono text-sm text-muted">{t("header.version")}</span>
          </div>
          <div
            role="group"
            aria-label={t("lang.toggle")}
            className="inline-flex overflow-hidden rounded-md border border-navy/15 text-xs font-semibold"
          >
            {LANGS.map((code) => (
              <button
                key={code}
                type="button"
                aria-pressed={lang === code}
                onClick={() => setLang(code)}
                className={cn(
                  "px-2.5 py-1.5",
                  lang === code ? "bg-navy text-white" : "bg-white text-navy hover:text-signal",
                )}
              >
                {t(code === "en" ? "lang.en" : "lang.fr")}
              </button>
            ))}
          </div>
        </div>
        <p className="mt-2 max-w-3xl text-sm leading-relaxed text-muted sm:text-base">
          {t("header.tagline")}
        </p>
      </div>
    </header>
  );
}
