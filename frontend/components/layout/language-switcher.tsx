"use client";

import { Languages } from "lucide-react";

import { Button } from "@/components/ui/button";
import { useI18n } from "@/lib/i18n";
import { cn } from "@/lib/utils";
import styles from "./language-switcher.module.css";

export function LanguageSwitcher({ className }: { className?: string }) {
  const { locale, setLocale, t } = useI18n();

  return (
    <div aria-label={t("common.language")} className={cn(styles.wrapper, className)} role="group">
      <div className={styles.label}>
        <Languages className={styles.icon} />
      </div>
      <Button
        aria-pressed={locale === "pt-BR"}
        className={cn(styles.button, locale === "pt-BR" && styles.buttonActive)}
        onClick={() => setLocale("pt-BR")}
        size="default"
        type="button"
        variant="ghost"
      >
        PT-BR
      </Button>
      <Button
        aria-pressed={locale === "en-US"}
        className={cn(styles.button, locale === "en-US" && styles.buttonActive)}
        onClick={() => setLocale("en-US")}
        size="default"
        type="button"
        variant="ghost"
      >
        EN-US
      </Button>
    </div>
  );
}
