"use client";

import { useEffect } from "react";
import { useParams, useRouter } from "next/navigation";
import { useReviewStore } from "@/lib/store/review-store";

export default function LegacyStudyPage() {
  const router = useRouter();
  const params = useParams<{ id: string }>();
  const setCurrentReviewVideoId = useReviewStore((state) => state.setCurrentReviewVideoId);

  useEffect(() => {
    if (!params.id) {
      router.replace("/dashboard");
      return;
    }

    setCurrentReviewVideoId(params.id);
    router.replace("/study/video-review");
  }, [params.id, router, setCurrentReviewVideoId]);

  return null;
}
