import Link from "next/link";
import { Sparkles } from "lucide-react";

import { LanguageSwitcher } from "@/components/layout/language-switcher";
import { Card, CardContent } from "@/components/ui/card";
import { useI18n } from "@/lib/i18n";
import styles from "./auth-shell.module.css";

type AuthShellProps = {
  title: string;
  subtitle: string;
  footerText: string;
  footerHref: string;
  footerLabel: string;
  children: React.ReactNode;
  featureCards?: { title: string; description: string }[];
};

export function AuthShell({
  title,
  subtitle,
  footerText,
  footerHref,
  footerLabel,
  children,
  featureCards = [],
}: AuthShellProps) {
  const { t } = useI18n();

  return (
    <div className={styles.wrapper}>
      <div className={styles.overlay} />
      <div className={styles.blurOne} />
      <div className={styles.blurTwo} />

      <div className={styles.container}>
        <Card className={styles.card}>
          <CardContent className={styles.content}>
            <div className={styles.header}>
              <div className={styles.brand}>
                <Sparkles className={styles.brandIcon} />
                Study Notes AI
              </div>
              <LanguageSwitcher />
              <h1 className={styles.title}>{title}</h1>
              <p className={styles.subtitle}>{subtitle}</p>
            </div>

            {children}

            {featureCards.length > 0 ? (
              <div className={styles.features}>
                {featureCards.map((item) => (
                  <div className={styles.featureCard} key={item.title}>
                    <p className={styles.featureTitle}>{item.title}</p>
                    <p className={styles.featureDescription}>{item.description}</p>
                  </div>
                ))}
              </div>
            ) : null}

            <p className={styles.footerText}>
              {footerText}{" "}
              <Link className={styles.footerLink} href={footerHref}>
                {footerLabel}
              </Link>
            </p>
          </CardContent>
        </Card>
      </div>

      <footer className={styles.footer}>
        <span>{t("auth.footer.privacy")}</span>
        <span>{t("auth.footer.terms")}</span>
        <span>{t("auth.footer.help")}</span>
      </footer>
    </div>
  );
}
