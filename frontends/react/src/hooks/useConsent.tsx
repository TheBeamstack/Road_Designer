// SPDX-License-Identifier: LicenseRef-BCL-1.1
// SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
import { createContext, useContext, useState, useSyncExternalStore, type ReactNode } from "react";
import { browserStorage, createConsentStore, type ConsentStore } from "@/lib/consent";

interface ConsentCtx {
  store: ConsentStore;
  storage: ReturnType<typeof browserStorage>;
}

export const ConsentContext = createContext<ConsentCtx | null>(null);

/** Outside LangProvider, so the language can be restored from and persisted to storage. */
export function ConsentProvider({ children }: { children: ReactNode }) {
  const [ctx] = useState<ConsentCtx>(() => {
    const storage = browserStorage();
    return { store: createConsentStore(storage), storage };
  });
  return <ConsentContext.Provider value={ctx}>{children}</ConsentContext.Provider>;
}

export function useConsent() {
  const ctx = useContext(ConsentContext);
  if (!ctx) throw new Error("useConsent() needs a <ConsentProvider>");
  const consent = useSyncExternalStore(ctx.store.subscribe, ctx.store.get);
  return { consent, choose: ctx.store.choose };
}
