// @vitest-environment happy-dom
// SPDX-License-Identifier: LicenseRef-BCL-1.1
// SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
import { readFileSync } from "node:fs";
import path from "node:path";
import { act, StrictMode, useState, type ReactNode } from "react";
import { createRoot, type Root } from "react-dom/client";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { CONSENT_VERSION, VISIT_GAP_MINUTES } from "../src/config";
import { ConsentProvider } from "../src/hooks/useConsent";
import { useDesignJob } from "../src/hooks/useDesignJob";
import { useUsageCounting } from "../src/hooks/useUsage";
import { getDesignStatus } from "../src/lib/api";
import type { JobStatus } from "../src/lib/types";

vi.mock("../src/lib/api", () => ({ getDesignStatus: vi.fn() }));

(globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true;

const MIN = 60_000;
const done = (id: string): JobStatus => ({ job_id: id, status: "done", files: null, warnings: null, error: null });

let root: Root | null = null;
let rerender: () => void = () => {};
let start: (id: string) => void = () => {};

/** The App's wiring: the real poller feeding the usage hook. */
function Harness() {
  const { job, startPolling } = useDesignJob();
  useUsageCounting(job);
  const [, setTick] = useState(0);
  rerender = () => setTick((n) => n + 1);
  start = startPolling;
  return null;
}

/** The hook fed a fresh done object on every render, as a poller that kept polling would. */
function FreshDone({ id }: { id: string }) {
  useUsageCounting(done(id));
  return null;
}

/** Mounts as main.tsx does, under StrictMode, which runs each effect twice. */
async function load(body: ReactNode = <Harness />) {
  if (root) act(() => root!.unmount());
  const container = document.createElement("div");
  document.body.replaceChildren(container);
  root = createRoot(container);
  await act(async () => {
    root!.render(
      <StrictMode>
        <ConsentProvider>{body}</ConsentProvider>
      </StrictMode>,
    );
  });
}

/** Starts polling job `id` and lets the poller reach done. */
async function finishJob(id: string) {
  vi.mocked(getDesignStatus).mockResolvedValue(done(id));
  await act(async () => start(id));
  await act(async () => {
    await vi.advanceTimersByTimeAsync(2000);
  });
}

function seedConsent(choice: "accepted" | "refused") {
  localStorage.setItem("rd.consent", JSON.stringify({ choice, version: CONSENT_VERSION, at: new Date().toISOString() }));
}

const usage = () => JSON.parse(localStorage.getItem("rd.usage")!);

describe("§16.3 anonymous run count", () => {
  beforeEach(() => {
    localStorage.clear();
    vi.useFakeTimers({ toFake: ["setInterval", "clearInterval", "setTimeout", "clearTimeout", "Date"] });
    vi.setSystemTime(new Date("2026-11-29T12:00:00Z"));
  });
  afterEach(() => {
    if (root) act(() => root!.unmount());
    root = null;
    vi.useRealTimers();
  });

  it.each<["absent" | "refused"]>([["absent"], ["refused"]])(
    "with consent %s, a page load and a done job write no rd.usage",
    async (state) => {
      if (state === "refused") seedConsent("refused");
      await load();
      await finishJob("j1");
      await act(async () => rerender());
      expect(localStorage.getItem("rd.usage")).toBeNull();
    },
  );

  it("with consent accepted, counts a visit only after VISIT_GAP_MINUTES and always moves last_seen", async () => {
    seedConsent("accepted");
    await load();
    expect(usage()).toEqual({ visits: 1, generations: 0, last_seen: "2026-11-29T12:00:00.000Z", asked: 0 });

    vi.setSystemTime(Date.now() + (VISIT_GAP_MINUTES - 1) * MIN);
    await load();
    expect(usage().visits).toBe(1);
    expect(usage().last_seen).toBe(new Date().toISOString());

    vi.setSystemTime(Date.now() + (VISIT_GAP_MINUTES - 1) * MIN);
    await load();
    expect(usage().visits).toBe(1);

    vi.setSystemTime(Date.now() + (VISIT_GAP_MINUTES + 1) * MIN);
    await load();
    expect(usage().visits).toBe(2);
    expect(usage().last_seen).toBe(new Date().toISOString());
  });

  it("counts a job reaching done once, however many times it re-renders done", async () => {
    seedConsent("accepted");
    await load();
    await finishJob("j1");
    await act(async () => vi.advanceTimersByTimeAsync(10_000));
    for (let i = 0; i < 5; i++) await act(async () => rerender());
    expect(usage().generations).toBe(1);

    await finishJob("j2");
    expect(usage().generations).toBe(2);
  });

  it("counts once when every render brings a new done object for the same job", async () => {
    seedConsent("accepted");
    await load(<FreshDone id="j1" />);
    for (let i = 0; i < 5; i++) {
      await act(async () => root!.render(<StrictMode><ConsentProvider><FreshDone id="j1" /></ConsentProvider></StrictMode>));
    }
    expect(usage().generations).toBe(1);
  });

  it("stores exactly the four fields and no identifier", async () => {
    seedConsent("accepted");
    await load();
    await finishJob("j1");
    expect(Object.keys(usage()).sort()).toEqual(["asked", "generations", "last_seen", "visits"]);
    expect(localStorage.getItem("rd.usage")).not.toContain("j1");
  });

  it("calls neither fetch nor src/lib/api.ts", () => {
    for (const f of ["src/lib/usage.ts", "src/hooks/useUsage.ts"]) {
      const src = readFileSync(path.resolve(__dirname, "..", f), "utf8");
      expect(src).not.toMatch(/\bfetch\b|lib\/api|XMLHttpRequest|sendBeacon/);
    }
  });
});
