// SPDX-License-Identifier: LicenseRef-BCL-1.1
// SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
// The visitor's storage choice (docs/INVARIANTS.md §16.2) and the language it lets persist (§16.1).
import { CONSENT_MAX_AGE_DAYS, CONSENT_VERSION } from "@/config";
import type { Lang } from "@/i18n/lang";

export const CONSENT_KEY = "rd.consent";
export const LANG_KEY = "rd.lang";
/** Keys written only under an accepted choice; a refusal removes any left from an older one. */
const CONSENTED_KEYS = [LANG_KEY, "rd.usage"];

export type ConsentChoice = "accepted" | "refused";

export interface ConsentRecord {
  choice: ConsentChoice;
  version: number;
  at: string;
}

type KV = Pick<Storage, "getItem" | "setItem" | "removeItem">;

/** localStorage, or null where the browser denies it; nothing is then stored and the banner shows. */
export function browserStorage(): KV | null {
  try {
    return window.localStorage;
  } catch {
    return null;
  }
}

/** The recorded choice, or null when absent, malformed, of another version or older than the max age. */
export function readConsent(storage: KV | null, now: Date = new Date()): ConsentRecord | null {
  let rec: unknown;
  try {
    rec = JSON.parse(storage?.getItem(CONSENT_KEY) ?? "null");
  } catch {
    return null;
  }
  if (!rec || typeof rec !== "object") return null;
  const { choice, version, at } = rec as Partial<ConsentRecord>;
  if (choice !== "accepted" && choice !== "refused") return null;
  if (version !== CONSENT_VERSION || typeof at !== "string") return null;
  const age = now.getTime() - Date.parse(at);
  if (!(age >= 0 && age <= CONSENT_MAX_AGE_DAYS * 86_400_000)) return null;
  return { choice, version, at };
}

export interface ConsentStore {
  get(): ConsentRecord | null;
  choose(choice: ConsentChoice): void;
  subscribe(listener: () => void): () => void;
}

export function createConsentStore(storage: KV | null, now: () => Date = () => new Date()): ConsentStore {
  let current = readConsent(storage, now());
  const listeners = new Set<() => void>();
  return {
    get: () => current,
    choose(choice) {
      current = { choice, version: CONSENT_VERSION, at: now().toISOString() };
      try {
        storage?.setItem(CONSENT_KEY, JSON.stringify(current));
        if (choice === "refused") CONSENTED_KEYS.forEach((k) => storage?.removeItem(k));
      } catch {
        // A full or denied storage keeps the choice for this page only.
      }
      listeners.forEach((l) => l());
    },
    subscribe(listener) {
      listeners.add(listener);
      return () => listeners.delete(listener);
    },
  };
}

/** The language stored under an accepted choice, else null. */
export function restoredLang(consent: ConsentStore, storage: KV | null): Lang | null {
  if (consent.get()?.choice !== "accepted") return null;
  const lang = storage?.getItem(LANG_KEY);
  return lang === "en" || lang === "fr" ? lang : null;
}

/** Writes the language on every switch, and once on acceptance, while the choice is accepted. */
export function persistLang(
  consent: ConsentStore,
  storage: KV | null,
  lang: { get(): Lang; subscribe(listener: () => void): () => void },
): () => void {
  const write = () => {
    if (consent.get()?.choice !== "accepted") return;
    try {
      storage?.setItem(LANG_KEY, lang.get());
    } catch {
      // Not persisted; the language still applies to this page.
    }
  };
  const offLang = lang.subscribe(write);
  const offConsent = consent.subscribe(write);
  return () => {
    offLang();
    offConsent();
  };
}
