import { PlayCircle } from "lucide-react";

import { Card, CardContent } from "@/components/ui/card";
import { useI18n } from "@/lib/i18n";
import { extractYouTubeId } from "@/lib/utils";
import styles from "./video-hero.module.css";

export function VideoHero({
  title,
  youtubeUrl,
}: {
  title: string;
  youtubeUrl: string;
}) {
  const { t } = useI18n();
  const videoId = extractYouTubeId(youtubeUrl);
  const embedUrl = `https://www.youtube.com/embed/${videoId}`;

  return (
    <Card className={styles.card}>
      <CardContent className={styles.content}>
        <div className={styles.header}>
          <p className={styles.breadcrumb}>{t("videoHero.breadcrumb")}</p>
          <h2 className={styles.title}>{title}</h2>
        </div>
        <div className={styles.mediaFrame}>
          <iframe
            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
            allowFullScreen
            className={styles.iframe}
            src={embedUrl}
            title={title}
          />
          <div className={styles.overlay} />
          <div className={styles.playCenter}>
            <div className={styles.playButton}>
              <PlayCircle className={styles.playIcon} />
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
