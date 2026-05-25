"use client";

import { create } from "zustand";
import { createJSONStorage, persist } from "zustand/middleware";

export type Locale = "pt-BR" | "en-US";

type LocaleState = {
  locale: Locale;
  setLocale: (locale: Locale) => void;
};

export const useLocaleStore = create<LocaleState>()(
  persist(
    (set) => ({
      locale: "pt-BR",
      setLocale: (locale) => set({ locale }),
    }),
    {
      name: "study-notes-locale",
      storage: createJSONStorage(() => localStorage),
    },
  ),
);
