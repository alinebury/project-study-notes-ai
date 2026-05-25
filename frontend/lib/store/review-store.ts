"use client";

import { create } from "zustand";
import { createJSONStorage, persist } from "zustand/middleware";

type ReviewState = {
  currentReviewVideoId: string | null;
  hasHydrated: boolean;
  setCurrentReviewVideoId: (videoId: string) => void;
  clearCurrentReviewVideoId: () => void;
  setHasHydrated: (hasHydrated: boolean) => void;
};

export const useReviewStore = create<ReviewState>()(
  persist(
    (set) => ({
      currentReviewVideoId: null,
      hasHydrated: false,
      setCurrentReviewVideoId: (videoId) => set({ currentReviewVideoId: videoId }),
      clearCurrentReviewVideoId: () => set({ currentReviewVideoId: null }),
      setHasHydrated: (hasHydrated) => set({ hasHydrated }),
    }),
    {
      name: "study-notes-review",
      storage: createJSONStorage(() => sessionStorage),
      partialize: (state) => ({
        currentReviewVideoId: state.currentReviewVideoId,
      }),
      onRehydrateStorage: () => (state) => {
        state?.setHasHydrated(true);
      },
    },
  ),
);
