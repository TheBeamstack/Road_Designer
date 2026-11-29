// SPDX-License-Identifier: LicenseRef-BCL-1.1
// SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
// The browser's own anonymous run count (docs/INVARIANTS.md §16.3), written only under an accepted choice,
// and the newsletter-ask condition it gates (§16.4).
import { NEWSLETTER_ASK_MAX_SHOWS, VISIT_GAP_MINUTES } from "@/config";
import type { ConsentStore } from "@/lib/consent";

export const USAGE_KEY = "rd.usage";

export interface Usage {
  visits: number;
  generations: number;
  /** ISO timestamp of the last page load counted or not, null before the first. */
  last_seen: string | null;
  /** How many times the newsletter ask was shown (§16.4). */
  asked: number;
}

type KV = Pick<Storage, "getItem" | "setItem">;

const count = (v: unknown) => (typeof v === "number" && Number.isInteger(v) && v >= 0 ? v : 0);

/** The stored count, its malformed or missing fields reset to zero. */
export function readUsage(storage: KV | null): Usage {
  let rec: Partial<Usage> = {};
  try {
    const parsed: unknown = JSON.parse(storage?.getItem(USAGE_KEY) ?? "null");
    if (parsed && typeof parsed === "object") rec = parsed as Partial<Usage>;
  } catch {
    // Malformed: start again from zero.
  }
  return {
    visits: count(rec.visits),
    generations: count(rec.generations),
    last_seen: typeof rec.last_seen === "string" && !Number.isNaN(Date.parse(rec.last_seen)) ? rec.last_seen : null,
    asked: count(rec.asked),
  };
}

/** Applies `change` and writes the result, only while the choice is accepted; returns what is stored. */
function update(consent: ConsentStore, storage: KV | null, change: (u: Usage) => Usage): Usage | null {
  if (consent.get()?.choice !== "accepted") return null;
  const next = change(readUsage(storage));
  try {
    storage?.setItem(
      USAGE_KEY,
      JSON.stringify({ visits: next.visits, generations: next.generations, last_seen: next.last_seen, asked: next.asked }),
    );
  } catch {
    // Not persisted; nothing else depends on it this page.
  }
  return next;
}

/** A page load: a visit when last_seen is older than VISIT_GAP_MINUTES, and last_seen always moves to now. */
export function recordVisit(consent: ConsentStore, storage: KV | null, now: Date = new Date()): Usage | null {
  return update(consent, storage, (u) => {
    const gapMs = VISIT_GAP_MINUTES * 60_000;
    const isNew = u.last_seen === null || now.getTime() - Date.parse(u.last_seen) > gapMs;
    return { ...u, visits: u.visits + (isNew ? 1 : 0), last_seen: now.toISOString() };
  });
}

/** One job that reached done. */
export function recordGeneration(consent: ConsentStore, storage: KV | null): Usage | null {
  return update(consent, storage, (u) => ({ ...u, generations: u.generations + 1 }));
}

/** Whether a deliverable download shows the newsletter ask first (§16.4). */
export function shouldAskNewsletter(consent: ConsentStore, storage: KV | null): boolean {
  if (consent.get()?.choice !== "accepted") return false;
  const u = readUsage(storage);
  return u.visits >= 2 && u.generations >= 2 && u.asked < NEWSLETTER_ASK_MAX_SHOWS;
}

/** The ask was shown once. */
export function recordAsk(consent: ConsentStore, storage: KV | null): Usage | null {
  return update(consent, storage, (u) => ({ ...u, asked: u.asked + 1 }));
}
