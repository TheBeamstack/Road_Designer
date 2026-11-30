import { useState } from "react";
import { Header } from "@/components/Header";
import { ContactFooter } from "@/components/ContactFooter";
import { SiteFooter } from "@/components/SiteFooter";
import { ConsentBanner } from "@/components/ConsentBanner";
import { DesignForm, type DesignFormSubmitPayload } from "@/components/DesignForm";
import { JobStatusPanel } from "@/components/JobStatusPanel";
import { PreviewPanel } from "@/components/PreviewPanel";
import { PrivacyNotice } from "@/components/PrivacyNotice";
import { createDesign, ApiError } from "@/lib/api";
import { useDesignJob } from "@/hooks/useDesignJob";
import { useUsageCounting } from "@/hooks/useUsage";
import { useT } from "@/i18n";

export default function App() {
  const { t } = useT();
  const { job, startPolling } = useDesignJob();
  useUsageCounting(job);
  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);

  async function handleSubmit(payload: DesignFormSubmitPayload) {
    setSubmitting(true);
    setSubmitError(null);
    try {
      const { job_id } = await createDesign(payload);
      startPolling(job_id);
    } catch (err) {
      setSubmitError(err instanceof ApiError ? err.message : t("app.submitFailed"));
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="min-h-screen bg-panel">
      <Header />

      <main className="mx-auto mt-6 max-w-6xl px-6 pb-10">
        {/* The one route besides "/"; the Worker serves index.html for it via wrangler.toml's not_found_handling. */}
        {window.location.pathname === "/privacy" ? (
          <PrivacyNotice />
        ) : (
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,1.1fr)]">
            <DesignForm onSubmit={handleSubmit} submitting={submitting} />

            <div className="flex flex-col gap-6">
              {submitError && (
                <div className="rounded-md border border-accent/40 bg-accent/5 p-3 text-sm text-accent">
                  {submitError}
                </div>
              )}
              <JobStatusPanel job={job} />
              {job?.status === "done" && <PreviewPanel jobId={job.job_id} />}
            </div>
          </div>
        )}
      </main>

      <ContactFooter />
      <SiteFooter />
      <ConsentBanner />
    </div>
  );
}
