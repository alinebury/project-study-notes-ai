"use client";

import Link from "next/link";
import { ArrowRight, Clock3 } from "lucide-react";
import { useRouter } from "next/navigation";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import type { Video } from "@/lib/api/client";
import { useI18n } from "@/lib/i18n";
import { useReviewStore } from "@/lib/store/review-store";
import { DeleteVideoButton } from "@/components/videos/delete-video-button";
import styles from "./study-card.module.css";

export function StudyCard({ video, token }: { video: Video; token?: string }) {
  const { locale, t } = useI18n();
  const router = useRouter();
  const setCurrentReviewVideoId = useReviewStore((state) => state.setCurrentReviewVideoId);
  const progress = video.summary ? 100 : 45;

  return (
    <Card className={styles.card}>
      <Link
        aria-label={t("studyCard.openAria", { title: video.title })}
        className={styles.linkOverlay}
        href="/study/video-review"
        onClick={(event) => {
          event.preventDefault();
          setCurrentReviewVideoId(video.id);
          router.push("/study/video-review");
        }}
      />
      <DeleteVideoButton
        className={styles.deleteButton}
        token={token}
        variant="icon"
        videoId={video.id}
        videoTitle={video.title}
      />
      <div className={styles.thumbnail} style={{ backgroundImage: `url(${video.thumbnail_url ?? ""})` }} />
      <CardContent className={styles.content}>
        <div className={styles.metaRow}>
          <Badge>{video.status === "completed" ? t("studyCard.badgeCompleted") : t("studyCard.badgeProcessing")}</Badge>
          <span className={styles.date}>{new Date(video.created_at).toLocaleDateString(locale)}</span>
        </div>

        <div>
          <h3 className={styles.title}>{video.title}</h3>
          <p className={styles.description}>{video.summary?.summary}</p>
        </div>

        <div className={styles.progressSection}>
          <div className={styles.progressHeader}>
            <span>{t("studyCard.progress")}</span>
            <span>{progress}%</span>
          </div>
          <div className={styles.progressTrack}>
            <div className={styles.progressFill} style={{ width: `${progress}%` }} />
          </div>
        </div>

        <div className={styles.footer}>
          <span className={styles.footerStatus}>
            <Clock3 className={styles.icon} />
            {t("studyCard.ready")}
          </span>
          <span className={styles.footerLink}>
            {t("studyCard.open")} <ArrowRight className={styles.icon} />
          </span>
        </div>
      </CardContent>
    </Card>
  );
}
