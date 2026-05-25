"use client";

import { useEffect, useMemo } from "react";
import { useRouter } from "next/navigation";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Sparkles, Clock3, Wand2, LoaderCircle } from "lucide-react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { toast } from "sonner";

import { StudyCard } from "@/components/dashboard/study-card";
import { AppShell } from "@/components/layout/app-shell";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { createVideo, fetchVideos } from "@/lib/api/client";
import { useI18n } from "@/lib/i18n";
import { useAuthStore } from "@/lib/store/auth-store";
import { createVideoSchema, type VideoSchema } from "@/lib/validations/auth";
import styles from "./dashboard.module.css";

function formatTotalStudyTime(totalSeconds: number, locale: string) {
  if (totalSeconds <= 0) {
    return locale === "pt-BR" ? "0 min" : "0 min";
  }

  const hours = Math.floor(totalSeconds / 3600);
  const minutes = Math.floor((totalSeconds % 3600) / 60);

  if (hours <= 0) {
    return locale === "pt-BR" ? `${minutes} min` : `${minutes} min`;
  }

  return locale === "pt-BR" ? `${hours}h ${minutes}min` : `${hours}h ${minutes}m`;
}

export default function DashboardPage() {
  const router = useRouter();
  const queryClient = useQueryClient();
  const { token, user } = useAuthStore();
  const { locale, t } = useI18n();
  const videoSchema = useMemo(() => createVideoSchema(locale), [locale]);

  const form = useForm<VideoSchema>({
    resolver: zodResolver(videoSchema),
    defaultValues: {
      youtube_url: "",
    },
  });

  useEffect(() => {
    if (!token) {
      router.replace("/auth/login");
    }
  }, [router, token]);

  const videosQuery = useQuery({
    queryKey: ["videos", token],
    queryFn: () => fetchVideos(token as string),
    enabled: Boolean(token),
  });

  const createVideoMutation = useMutation({
    mutationFn: (payload: VideoSchema) => createVideo(token as string, payload),
    onSuccess: () => {
      toast.success(t("dashboard.summaryCreated"));
      queryClient.invalidateQueries({ queryKey: ["videos", token] });
      form.reset();
    },
    onError: (error: Error) => {
      toast.error(error.message);
    },
  });

  const items = videosQuery.data?.items ?? [];
  const totalStudyTime = formatTotalStudyTime(
    items.reduce((total, video) => total + (video.duration_seconds ?? 0), 0),
    locale,
  );

  return (
    <AppShell
      subtitle={t("dashboard.subtitle", { name: user?.name ?? t("common.student") })}
      title={t("dashboard.title")}
    >
      <div className={styles.topGrid}>
        <Card>
          <CardContent className={styles.cardContent}>
            <div className={styles.cardHeader}>
              <div className={styles.iconPrimary}>
                <Sparkles className={styles.headerIcon} />
              </div>
              <div>
                <p className={styles.eyebrow}>{t("dashboard.uploadEyebrow")}</p>
                <h2 className={styles.title}>{t("dashboard.uploadTitle")}</h2>
              </div>
            </div>

            <form className={styles.form} onSubmit={form.handleSubmit((values) => createVideoMutation.mutate(values))}>
              <div className={styles.field}>
                <label className={styles.label} htmlFor="youtube_url">
                  {t("dashboard.youtubeUrlLabel")}
                </label>
                <Input id="youtube_url" placeholder={t("dashboard.youtubeUrlPlaceholder")} {...form.register("youtube_url")} />
                {form.formState.errors.youtube_url ? <p className={styles.error}>{form.formState.errors.youtube_url.message}</p> : null}
              </div>

              <Button size="lg" type="submit">
                {createVideoMutation.isPending ? <LoaderCircle className="size-4 animate-spin" /> : <Wand2 className="size-4" />}
                {t("dashboard.submit")}
              </Button>
            </form>
          </CardContent>
        </Card>

        <Card>
          <CardContent className={styles.cardContent}>
            <div className={styles.cardHeader}>
              <div className={styles.iconSecondary}>
                <Clock3 className={styles.headerIcon} />
              </div>
              <div>
                <p className={styles.eyebrow}>{t("dashboard.focusEyebrow")}</p>
                <h2 className={styles.title}>{t("dashboard.focusTitle")}</h2>
              </div>
            </div>

            <div className={styles.widgetGrid}>
              <div className={styles.statCard}>
                <p className={styles.statLabel}>{t("dashboard.studyTime")}</p>
                <p className={styles.statValue}>{totalStudyTime}</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      <section className={styles.section}>
        <div>
          <div>
            <h2 className={styles.sectionTitle}>{t("dashboard.sectionTitle")}</h2>
            <p className={styles.sectionDescription}>{t("dashboard.sectionDescription")}</p>
          </div>
        </div>

        {videosQuery.isLoading ? (
          <div className={styles.skeletonGrid}>
            {Array.from({ length: 3 }).map((_, index) => (
              <Card className={styles.skeletonCard} key={index}>
                <div className={styles.skeletonMedia} />
                <CardContent className={styles.skeletonContent}>
                  <div className={styles.skeletonSmall} />
                  <div className={styles.skeletonMedium} />
                  <div className={styles.skeletonLarge} />
                </CardContent>
              </Card>
            ))}
          </div>
        ) : (
          <div className={styles.studyGrid}>
            {items.length === 0 ? (
              <Card className={styles.emptyStateCard}>
                <CardContent className={styles.emptyStateContent}>
                  <p className={styles.emptyStateTitle}>{t("dashboard.emptyTitle")}</p>
                  <p className={styles.emptyStateText}>{t("dashboard.emptyText")}</p>
                </CardContent>
              </Card>
            ) : null}
            {items.map((video) => (
              <StudyCard key={video.id} token={token ?? undefined} video={video} />
            ))}
          </div>
        )}
      </section>
    </AppShell>
  );
}
