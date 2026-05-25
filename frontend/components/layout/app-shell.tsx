"use client";

import Link from "next/link";
import { Bell, Library, LogOut, Settings, Sparkles, Wand2 } from "lucide-react";
import { useRouter } from "next/navigation";

import { LanguageSwitcher } from "@/components/layout/language-switcher";
import { Button } from "@/components/ui/button";
import { useI18n } from "@/lib/i18n";
import { useAuthStore } from "@/lib/store/auth-store";
import { useReviewStore } from "@/lib/store/review-store";
import { cn } from "@/lib/utils";
import styles from "./app-shell.module.css";

export function AppShell({
  children,
  title,
  subtitle,
  headerLeading,
}: {
  children: React.ReactNode;
  title: string;
  subtitle: string;
  headerLeading?: React.ReactNode;
}) {
  const router = useRouter();
  const { user, clearSession } = useAuthStore();
  const clearCurrentReviewVideoId = useReviewStore((state) => state.clearCurrentReviewVideoId);
  const { t } = useI18n();

  const sidebarItems = [
    { label: t("shell.nav.library"), href: "/dashboard", icon: Library },
    { label: t("shell.nav.studyGroups"), href: "/dashboard", icon: Sparkles },
    { label: t("shell.nav.flashcards"), href: "/dashboard", icon: Wand2 },
    { label: t("shell.nav.settings"), href: "/dashboard", icon: Settings },
  ];

  return (
    <div className={styles.shell}>
      <aside className={styles.sidebar}>
        <div className={styles.sidebarCard}>
          <p className={styles.sidebarTitle}>{t("shell.nav.dashboard")}</p>
          <p className={styles.sidebarSubtitle}>{t("shell.brand.subtitle")}</p>
        </div>

        <nav className={styles.nav}>
          {sidebarItems.map(({ href, icon: Icon, label }, index) => (
            <Link
              className={cn(
                styles.navItem,
                index === 0 && styles.navItemActive,
              )}
              href={href}
              key={label}
            >
              <Icon className={styles.navIcon} />
              {label}
            </Link>
          ))}
        </nav>
      </aside>

      <div className={styles.content}>
        <header className={styles.header}>
          <div className={styles.headerInner}>
            <div className={styles.headerInfo}>
              {headerLeading ? <div className={styles.headerLeading}>{headerLeading}</div> : null}
              <div>
                <p className={styles.headerSubtitle}>{subtitle}</p>
                <h1 className={styles.headerTitle}>{title}</h1>
              </div>
            </div>

            <div className={styles.headerActions}>
              <LanguageSwitcher />
              <Button size="icon" variant="secondary" aria-label={t("shell.notifications")}>
                <Bell className={styles.navIcon} />
              </Button>
              <div className={styles.userChip}>{user?.name ?? t("common.guest")}</div>
              <Button
                variant="ghost"
                onClick={() => {
                  clearCurrentReviewVideoId();
                  clearSession();
                  router.push("/auth/login");
                }}
              >
                <LogOut className={styles.logoutIcon} />
                {t("shell.logout")}
              </Button>
            </div>
          </div>
        </header>

        <main className={styles.main}>{children}</main>
      </div>
    </div>
  );
}
