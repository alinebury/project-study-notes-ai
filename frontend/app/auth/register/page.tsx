"use client";

import { useMemo } from "react";
import { useRouter } from "next/navigation";
import { useMutation } from "@tanstack/react-query";
import { LoaderCircle, Mail, UserRound, LockKeyhole } from "lucide-react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { toast } from "sonner";

import { AuthShell } from "@/components/auth/auth-shell";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { register } from "@/lib/api/client";
import { useI18n } from "@/lib/i18n";
import { useAuthStore } from "@/lib/store/auth-store";
import { createRegisterSchema, type RegisterSchema } from "@/lib/validations/auth";
import styles from "./register.module.css";

export default function RegisterPage() {
  const router = useRouter();
  const setSession = useAuthStore((state) => state.setSession);
  const { locale, t } = useI18n();
  const registerSchema = useMemo(() => createRegisterSchema(locale), [locale]);
  const featureCards = [
    {
      title: t("auth.feature.focusTitle"),
      description: t("auth.feature.focusDescription"),
    },
    {
      title: t("auth.feature.insightsTitle"),
      description: t("auth.feature.insightsDescription"),
    },
  ];
  const form = useForm<RegisterSchema>({
    resolver: zodResolver(registerSchema),
    defaultValues: {
      name: "",
      email: "",
      password: "",
    },
  });

  const mutation = useMutation({
    mutationFn: register,
    onSuccess: (data) => {
      setSession(data.access_token, data.user);
      toast.success(t("auth.register.success"));
      router.push("/dashboard");
    },
    onError: (error: Error) => {
      toast.error(error.message);
    },
  });

  return (
    <AuthShell
      featureCards={featureCards}
      footerHref="/auth/login"
      footerLabel={t("auth.register.footerLabel")}
      footerText={t("auth.register.footerText")}
      subtitle={t("auth.register.subtitle")}
      title={t("auth.register.title")}
    >
      <form className={styles.form} onSubmit={form.handleSubmit((values) => mutation.mutate(values))}>
        <div className={styles.field}>
          <label className={styles.label} htmlFor="name">
            {t("common.name")}
          </label>
          <div className={styles.inputWrap}>
            <UserRound className={styles.inputIcon} />
            <Input className={styles.inputWithIcon} id="name" placeholder={t("common.nicknamePlaceholder")} {...form.register("name")} />
          </div>
          {form.formState.errors.name ? <p className={styles.error}>{form.formState.errors.name.message}</p> : null}
        </div>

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
          <label className={styles.label} htmlFor="password">
            {t("common.password")}
          </label>
          <div className={styles.inputWrap}>
            <LockKeyhole className={styles.inputIcon} />
            <Input
              className={styles.inputWithIcon}
              id="password"
              placeholder={t("auth.register.passwordPlaceholder")}
              type="password"
              {...form.register("password")}
            />
          </div>
          {form.formState.errors.password ? <p className={styles.error}>{form.formState.errors.password.message}</p> : null}
        </div>

        <Button className="w-full" size="lg" type="submit">
          {mutation.isPending ? <LoaderCircle className="size-4 animate-spin" /> : null}
          {t("auth.register.submit")}
        </Button>
      </form>
    </AuthShell>
  );
}
