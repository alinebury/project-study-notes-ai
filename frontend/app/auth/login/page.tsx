"use client";

import { useMemo } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useMutation } from "@tanstack/react-query";
import { Mail, LockKeyhole, LoaderCircle } from "lucide-react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { toast } from "sonner";

import { AuthShell } from "@/components/auth/auth-shell";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { login } from "@/lib/api/client";
import { useI18n } from "@/lib/i18n";
import { useAuthStore } from "@/lib/store/auth-store";
import { createLoginSchema, type LoginSchema } from "@/lib/validations/auth";
import styles from "./login.module.css";

export default function LoginPage() {
  const router = useRouter();
  const setSession = useAuthStore((state) => state.setSession);
  const { locale, t } = useI18n();
  const loginSchema = useMemo(() => createLoginSchema(locale), [locale]);
  const form = useForm<LoginSchema>({
    resolver: zodResolver(loginSchema),
    defaultValues: {
      email: "demo@studynotes.ai",
      password: "Password123",
    },
  });

  const mutation = useMutation({
    mutationFn: login,
    onSuccess: (data) => {
      setSession(data.access_token, data.user);
      router.push("/dashboard");
    },
    onError: (error: Error) => {
      toast.error(error.message);
    },
  });

  return (
    <AuthShell
      footerHref="/auth/register"
      footerLabel={t("auth.login.footerLabel")}
      footerText={t("auth.login.footerText")}
      subtitle={t("auth.login.subtitle")}
      title={t("auth.login.title")}
    >
      <form className={styles.form} onSubmit={form.handleSubmit((values) => mutation.mutate(values))}>
        <div className={styles.field}>
          <label className={styles.label} htmlFor="email">
            {t("common.email")}
          </label>
          <div className={styles.inputWrap}>
            <Mail className={styles.inputIcon} />
            <Input className={styles.inputWithIcon} id="email" placeholder={t("common.emailPlaceholder")} {...form.register("email")} />
          </div>
          {form.formState.errors.email ? <p className={styles.error}>{form.formState.errors.email.message}</p> : null}
        </div>

        <div className={styles.field}>
          <div className={styles.fieldHeader}>
            <label className={styles.label} htmlFor="password">
              {t("common.password")}
            </label>
            <Link className={styles.forgotLink} href="/auth/register">
              {t("auth.login.forgotPassword")}
            </Link>
          </div>
          <div className={styles.inputWrap}>
            <LockKeyhole className={styles.inputIcon} />
            <Input
              className={styles.inputWithIcon}
              id="password"
              placeholder={t("auth.login.passwordPlaceholder")}
              type="password"
              {...form.register("password")}
            />
          </div>
          {form.formState.errors.password ? <p className={styles.error}>{form.formState.errors.password.message}</p> : null}
        </div>

        <Button className="w-full" size="lg" type="submit">
          {mutation.isPending ? <LoaderCircle className="size-4 animate-spin" /> : null}
          {t("auth.login.submit")}
        </Button>

        <div className={styles.divider}>
          <div className={styles.dividerLine} />
          {t("common.orContinueWith")}
          <div className={styles.dividerLine} />
        </div>

        <div className={styles.socialGrid}>
          <Button type="button" variant="secondary">
            Google
          </Button>
          <Button type="button" variant="secondary">
            Apple
          </Button>
        </div>
      </form>
    </AuthShell>
  );
}
