// @vitest-environment happy-dom
// SPDX-License-Identifier: LicenseRef-BCL-1.1
// SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
import { act } from "react";
import { createRoot, type Root } from "react-dom/client";
import { afterEach, describe, expect, it, vi } from "vitest";
import { JobStatusPanel, statusLabel } from "../src/components/JobStatusPanel";
import { ConsentProvider } from "../src/hooks/useConsent";
import { LangProvider } from "../src/i18n";
import { translate } from "../src/i18n/lang";
import type { JobStatus } from "../src/lib/types";

vi.mock("../src/lib/api", () => ({ fileDownloadUrl: (u: string) => u }));

(globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true;

const JOB = {
  job_id: "j1",
  status: "done",
  files: { dxf: "/f/dxf", xlsx: "/f/xlsx", pdf_plan: "/f/pdf_plan", pdf_pt: "/f/pdf_pt", ifc: "/designs/j1/files/ifc" },
  warnings: null,
  error: null,
} as JobStatus;

let root: Root | null = null;
afterEach(() => {
  act(() => root?.unmount());
  root = null;
});

describe("§22.3 IFC in the SPA", () => {
  it("offers the IFC download under its own label and filename", async () => {
    const container = document.createElement("div");
    document.body.replaceChildren(container);
    root = createRoot(container);
    await act(async () => {
      root!.render(
        <ConsentProvider>
          <LangProvider>
            <JobStatusPanel job={JOB} />
          </LangProvider>
        </ConsentProvider>,
      );
    });
    const link = container.querySelector('a[href="/designs/j1/files/ifc"]');
    expect(link).not.toBeNull();
    expect(link!.getAttribute("download")).toBe("road_design.ifc");
    expect(link!.textContent).toContain(translate("en", "job.download.ifc"));
  });

  it("maps the IFC stage in both languages", () => {
    const job = { job_id: "j", status: "running", stage: "IFC", page: null, pages: null } as JobStatus;
    expect(statusLabel("en", job)).toBe("IFC…");
    expect(statusLabel("fr", job)).toBe("IFC…");
    expect(translate("fr", "job.download.ifc")).toBe("IFC 4.3");
  });
});
