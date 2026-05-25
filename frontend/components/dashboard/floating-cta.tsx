import { Sparkles } from "lucide-react";

import { Card, CardContent } from "@/components/ui/card";
import { useI18n } from "@/lib/i18n";
import styles from "./floating-cta.module.css";

export function FloatingCTA() {
  const { t } = useI18n();

  return (
    <Card className={styles.card}>
      <CardContent className={styles.content}>
        <div>
          <p className={styles.title}>{t("floating.title")}</p>
          <p className={styles.text}>{t("floating.text")}</p>
        </div>
        <div className={styles.iconWrap}>
          <Sparkles className={styles.icon} />
        </div>
      </CardContent>
    </Card>
  );
}
