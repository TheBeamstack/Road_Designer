// SPDX-License-Identifier: LicenseRef-BCL-1.1
// SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
import { useContext, useEffect, useRef } from "react";
import { ConsentContext } from "@/hooks/useConsent";
import { recordGeneration, recordVisit } from "@/lib/usage";
import type { JobStatus } from "@/lib/types";

/**
 * Counts this page load as a visit (again on acceptance, so a first visit counts) and each job once
 * when it reaches done, however often the poller re-renders it. Writes nothing unless accepted.
 */
export function useUsageCounting(job: JobStatus | null) {
  const ctx = useContext(ConsentContext);
  const counted = useRef<string | null>(null);

  useEffect(() => {
    if (!ctx) return;
    const visit = () => recordVisit(ctx.store, ctx.storage);
    visit();
    return ctx.store.subscribe(visit);
  }, [ctx]);

  useEffect(() => {
    if (!ctx || job?.status !== "done" || counted.current === job.job_id) return;
    counted.current = job.job_id;
    recordGeneration(ctx.store, ctx.storage);
  }, [ctx, job]);
}
