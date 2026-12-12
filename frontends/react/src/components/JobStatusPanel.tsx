import { useCallback, useContext, useState, type MouseEvent } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { NewsletterAsk } from "@/components/NewsletterAsk";
import { ConsentContext } from "@/hooks/useConsent";
import { fileDownloadUrl } from "@/lib/api";
import { startDownload } from "@/lib/download";
import { recordAsk, shouldAskNewsletter } from "@/lib/usage";
import type { JobStatus } from "@/lib/types";
import { useT, type MessageKey } from "@/i18n";
import { translate, type Lang } from "@/i18n/lang";
import { stageText } from "@/i18n/stages";

const STATUS_META: Record<JobStatus["status"], { label: MessageKey; dot: string }> = {
  queued: { label: "job.queued", dot: "bg-muted" },
  running: { label: "job.running", dot: "bg-amber-500 animate-pulse" },
  done: { label: "job.done", dot: "bg-emerald-500" },
  error: { label: "job.error", dot: "bg-accent" },
};

export function statusLabel(lang: Lang, job: JobStatus): string {
  if (job.status !== "running" || !job.stage) return translate(lang, STATUS_META[job.status].label);
  const counter =
    job.page != null && job.pages != null
      ? translate(lang, "job.pageCounter", { page: String(job.page), pages: String(job.pages) })
      : "";
  return translate(lang, "job.stage", { stage: stageText(lang, job.stage), counter });
}

// Filenames are the engine's deliverable names, French in both languages (§16).
const DOWNLOADS: { kind: keyof NonNullable<JobStatus["files"]>; label: MessageKey; filename: string }[] = [
  { kind: "dxf", label: "job.download.dxf", filename: "road_design.dxf" },
  { kind: "xlsx", label: "job.download.xlsx", filename: "tableau_profil_en_long.xlsx" },
  { kind: "pdf_plan", label: "job.download.pdfPlan", filename: "plan_par_sections.pdf" },
  { kind: "pdf_pt", label: "job.download.pdfPt", filename: "profils_en_travers.pdf" },
  { kind: "ifc", label: "job.download.ifc", filename: "road_design.ifc" },
];

function DownloadIcon() {
  return (
    <svg viewBox="0 0 16 16" className="h-3.5 w-3.5" fill="none" aria-hidden>
      <path d="M8 2v8m0 0-3-3m3 3 3-3" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M2.5 12.5v1a1 1 0 0 0 1 1h9a1 1 0 0 0 1-1v-1" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" />
    </svg>
  );
}

function EmptyStateIcon() {
  return (
    <svg viewBox="0 0 48 48" className="h-10 w-10 text-navy/15" fill="none" aria-hidden>
      <rect x="8" y="6" width="28" height="36" rx="2" stroke="currentColor" strokeWidth="2" />
      <path d="M14 16h16M14 23h16M14 30h10" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
      <circle cx="34" cy="34" r="9" fill="white" stroke="currentColor" strokeWidth="2" />
      <path d="M34 30v8m-4-4h8" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
    </svg>
  );
}

export function JobStatusPanel({ job }: { job: JobStatus | null }) {
  const { lang, t } = useT();
  const consent = useContext(ConsentContext);
  const [held, setHeld] = useState<{ url: string; filename: string } | null>(null);
  const release = useCallback(() => {
    setHeld(null);
    if (held) startDownload(held.url, held.filename);
  }, [held]);

  /** Holds the link's own download behind the ask when §16.4's condition is met. */
  function onDownload(e: MouseEvent, url: string, filename: string) {
    if (!consent || !shouldAskNewsletter(consent.store, consent.storage)) return;
    e.preventDefault();
    recordAsk(consent.store, consent.storage);
    setHeld({ url, filename });
  }

  if (!job) {
    return (
      <Card>
        <CardContent className="flex flex-col items-center gap-3 py-10 text-center">
          <EmptyStateIcon />
          <p className="max-w-xs text-sm text-muted">
            {t("job.empty", { generate: t("form.generate") })}
          </p>
        </CardContent>
      </Card>
    );
  }

  const meta = STATUS_META[job.status];

  return (
    <Card>
      <CardHeader className="flex flex-row items-center gap-2">
        <span className={`h-2.5 w-2.5 rounded-full ${meta.dot}`} aria-hidden />
        <CardTitle>{statusLabel(lang, job)}</CardTitle>
      </CardHeader>
      <CardContent className="flex flex-col gap-4">
        {job.status === "error" && (
          <p className="rounded-md bg-accent/5 p-3 text-sm text-accent">{job.error}</p>
        )}

        {job.status === "done" && job.files && (
          <div className="grid grid-cols-2 gap-2">
            {DOWNLOADS.map((d) => {
              const url = fileDownloadUrl(job.files![d.kind]);
              return (
                <a key={d.kind} href={url} download={d.filename} onClick={(e) => onDownload(e, url, d.filename)}>
                  <Button type="button" variant="outline" className="w-full gap-1.5">
                    <DownloadIcon />
                    {t(d.label)}
                  </Button>
                </a>
              );
            })}
          </div>
        )}
        {held && <NewsletterAsk download={release} />}

        {job.warnings && job.warnings.length > 0 && (
          <div className="rounded-md border border-amber-300 bg-amber-50 p-3">
            <p className="text-sm font-semibold text-amber-800">
              {t("job.warnings", { count: String(job.warnings.length) })}
            </p>
            <ul className="mt-1 list-disc pl-5 text-xs text-amber-800">
              {job.warnings.map((w, i) => (
                <li key={i}>{w}</li>
              ))}
            </ul>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
