// SPDX-License-Identifier: LicenseRef-BCL-1.1
// SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
import { createContext, useContext, useState, useSyncExternalStore, type ReactNode } from "react";
import type { MessageKey } from "./en";
import { createLangStore, initialLang, translate, type Lang, type LangStore } from "./lang";

const LangContext = createContext<LangStore | null>(null);

export function LangProvider({ children }: { children: ReactNode }) {
  const [store] = useState(() => createLangStore(initialLang(navigator.language)));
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
