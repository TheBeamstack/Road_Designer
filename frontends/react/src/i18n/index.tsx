// SPDX-License-Identifier: LicenseRef-BCL-1.1
// SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
import { createContext, useContext, useEffect, useState, useSyncExternalStore, type ReactNode } from "react";
import { ConsentContext } from "@/hooks/useConsent";
import { persistLang, restoredLang } from "@/lib/consent";
import type { MessageKey } from "./en";
import { createLangStore, initialLang, translate, type Lang, type LangStore } from "./lang";

const LangContext = createContext<LangStore | null>(null);

/** Inside a ConsentProvider the language is restored and persisted under an accepted choice only. */
export function LangProvider({ children }: { children: ReactNode }) {
  const consent = useContext(ConsentContext);
  const [store] = useState(() =>
    createLangStore(
      (consent && restoredLang(consent.store, consent.storage)) ?? initialLang(navigator.language),
    ),
  );
  useEffect(
    () => (consent ? persistLang(consent.store, consent.storage, store) : undefined),
    [consent, store],
  );
  return <LangContext.Provider value={store}>{children}</LangContext.Provider>;
}

export function useT() {
  const store = useContext(LangContext);
  if (!store) throw new Error("useT() needs a <LangProvider>");
  const lang = useSyncExternalStore(store.subscribe, store.get);
  return {
    lang,
    setLang: (next: Lang) => store.set(next),
    t: (key: MessageKey, vars?: Record<string, string>) => translate(lang, key, vars),
  };
}

export type { Lang, MessageKey };
