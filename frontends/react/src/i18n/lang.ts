// SPDX-License-Identifier: LicenseRef-BCL-1.1
// SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
// The active interface language (docs/INVARIANTS.md §16.1); src/lib/consent.ts persists it.
import { en, type MessageKey } from "./en";
import { fr } from "./fr";

export type Lang = "en" | "fr";

export const tables: Record<Lang, Record<MessageKey, string>> = { en, fr };

export function initialLang(navigatorLanguage: string | null | undefined): Lang {
  return (navigatorLanguage ?? "").toLowerCase().startsWith("fr") ? "fr" : "en";
}

export function translate(
  lang: Lang,
  key: MessageKey,
  vars: Record<string, string> = {},
): string {
  return tables[lang][key].replace(/\{(\w+)\}/g, (m, name: string) => vars[name] ?? m);
}

export interface LangStore {
  get(): Lang;
  set(lang: Lang): void;
  subscribe(listener: () => void): () => void;
}

/** A store whose every value, the initial one included, is mirrored to <html lang>. */
export function createLangStore(initial: Lang): LangStore {
  let current = initial;
  const listeners = new Set<() => void>();
  document.documentElement.lang = current;
  return {
    get: () => current,
    set(lang) {
      current = lang;
      document.documentElement.lang = lang;
      listeners.forEach((l) => l());
    },
    subscribe(listener) {
      listeners.add(listener);
      return () => listeners.delete(listener);
    },
  };
}
