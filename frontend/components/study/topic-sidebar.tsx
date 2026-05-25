import { Lightbulb } from "lucide-react";

import { Card, CardContent } from "@/components/ui/card";
import { useI18n } from "@/lib/i18n";
import { cn } from "@/lib/utils";
import styles from "./topic-sidebar.module.css";

export function TopicSidebar({ topics }: { topics: string[] }) {
  const { t } = useI18n();

  return (
    <div className={styles.wrapper}>
      <Card>
        <CardContent className={styles.content}>
          <p className={styles.title}>{t("sidebar.topics")}</p>
          {topics.map((topic, index) => (
            <div
              className={cn(
                styles.topicItem,
                index === 0 && styles.topicItemActive,
              )}
              key={topic}
            >
              <span className={styles.topicIndex}>{String(index + 1).padStart(2, "0")}</span>
              {topic}
            </div>
          ))}
        </CardContent>
      </Card>

      <Card className={styles.tipCard}>
        <CardContent className={styles.tipContent}>
          <div className={styles.tipIconWrap}>
            <Lightbulb className={styles.tipIcon} />
          </div>
          <div>
            <p className={styles.tipTitle}>{t("sidebar.tipTitle")}</p>
            <p className={styles.tipText}>{t("sidebar.tipText")}</p>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
