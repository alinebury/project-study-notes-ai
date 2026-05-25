"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import { ArrowLeft, Download, Library, Share2, Wand2 } from "lucide-react";

import { AppShell } from "@/components/layout/app-shell";
import { TopicSidebar } from "@/components/study/topic-sidebar";
import { VideoHero } from "@/components/study/video-hero";
import { DeleteVideoButton } from "@/components/videos/delete-video-button";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { fetchSummary, fetchVideos } from "@/lib/api/client";
import { useI18n } from "@/lib/i18n";
import { useAuthStore } from "@/lib/store/auth-store";
import { useReviewStore } from "@/lib/store/review-store";
import styles from "../[id]/study.module.css";

export default function VideoReviewPage() {
  const router = useRouter();
  const { token, user } = useAuthStore();
  const { currentReviewVideoId, hasHydrated, clearCurrentReviewVideoId } = useReviewStore();
  const { t } = useI18n();

  useEffect(() => {
    if (!token) {
      router.replace("/auth/login");
    }
  }, [router, token]);

  useEffect(() => {
    if (hasHydrated && token && !currentReviewVideoId) {
      router.replace("/dashboard");
    }
  }, [currentReviewVideoId, hasHydrated, router, token]);

  const videosQuery = useQuery({
    queryKey: ["videos", token],
    queryFn: () => fetchVideos(token as string),
    enabled: Boolean(token && hasHydrated),
  });

  const video = videosQuery.data?.items.find((item) => item.id === currentReviewVideoId);

  useEffect(() => {
    if (hasHydrated && currentReviewVideoId && videosQuery.isFetched && !video) {
      clearCurrentReviewVideoId();
      router.replace("/dashboard");
    }
  }, [clearCurrentReviewVideoId, currentReviewVideoId, hasHydrated, router, video, videosQuery.isFetched]);

  const summaryQuery = useQuery({
    queryKey: ["summary", token, currentReviewVideoId],
    queryFn: () => fetchSummary(token as string, currentReviewVideoId as string),
    enabled: Boolean(token && currentReviewVideoId),
  });

  const summary = summaryQuery.data;
  const reviewBackButton = (
    <Button
      aria-label={t("study.backToDashboard")}
      onClick={() => router.push("/dashboard")}
      size="icon"
      type="button"
      variant="secondary"
    >
      <ArrowLeft className={styles.actionIcon} />
    </Button>
  );

  return (
    <AppShell
      headerLeading={reviewBackButton}
      subtitle={t("study.subtitle", { name: user?.name ?? t("common.student") })}
      title={video?.title ?? t("study.pageTitle")}
    >
      <div className={styles.layout}>
        <div className={styles.sidebar}>
          <TopicSidebar topics={summary?.topics ?? []} />
        </div>

        <div className={styles.content}>
          {video ? <VideoHero title={video.title} youtubeUrl={video.youtube_url} /> : null}

          <Card>
            <CardContent className={styles.summaryContent}>
              <section className={styles.section}>
                <p className={styles.sectionTitle}>{t("study.topicExplanation")}</p>
                <div className={`${styles.explanation} reading-content`}>
                  <p>{summary?.summary}</p>
                </div>
              </section>

              <section className={styles.topicsGrid}>
                {(summary?.topics ?? []).map((topic) => (
                  <div className={styles.topicCard} key={topic}>
                    <p className={styles.topicCardTitle}>{topic}</p>
                    <p className={styles.topicCardText}>{t("study.topicCardText")}</p>
                  </div>
                ))}
              </section>

              <section className={styles.cornellGrid}>
                <div className={styles.column}>
                  <p className={styles.sectionTitle}>{t("study.questions")}</p>
                  {(summary?.cornell_questions ?? []).map((question) => (
                    <div className={styles.qaCard} key={question}>
                      {question}
                    </div>
                  ))}
                </div>

                <div className={styles.column}>
                  <p className={styles.sectionTitle}>{t("study.notes")}</p>
                  {(summary?.cornell_notes ?? []).map((note) => (
                    <div className={styles.noteCard} key={note}>
                      {note}
                    </div>
                  ))}
                </div>
              </section>

              <section className={styles.magicSummary}>
                <p className={styles.sectionTitle}>{t("study.magicSummary")}</p>
                <p className={styles.magicSummaryText}>{summary?.final_summary}</p>
              </section>
            </CardContent>
          </Card>

          <Card className={styles.actionCard}>
            <CardContent className={styles.actionContent}>
              <Button variant="secondary">
                <Download className={styles.actionIcon} />
                {t("study.exportPdf")}
              </Button>
              <Button variant="secondary">
                <Library className={styles.actionIcon} />
                {t("study.saveToLibrary")}
              </Button>
              <Button>
                <Wand2 className={styles.actionIcon} />
                {t("study.generateFlashcards")}
              </Button>
              <Button variant="secondary">
                <Share2 className={styles.actionIcon} />
                {t("study.shareSummary")}
              </Button>
              {video ? (
                <DeleteVideoButton
                  className={styles.deleteButton}
                  onDeleted={() => {
                    clearCurrentReviewVideoId();
                    router.replace("/dashboard");
                  }}
                  token={token ?? undefined}
                  variant="button"
                  videoId={video.id}
                  videoTitle={video.title}
                />
              ) : null}
            </CardContent>
          </Card>
        </div>
      </div>
    </AppShell>
  );
}
