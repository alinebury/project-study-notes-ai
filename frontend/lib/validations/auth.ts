import { z } from "zod";

import type { TranslationKey } from "@/lib/i18n/translations";
import { translate } from "@/lib/i18n";
import type { Locale } from "@/lib/store/locale-store";

function t(locale: Locale, key: TranslationKey) {
  return translate(locale, key);
}

export function createLoginSchema(locale: Locale) {
  return z.object({
    email: z.string().email(t(locale, "validation.invalidEmail")),
    password: z.string().min(8, t(locale, "validation.passwordMin")),
  });
}

export function createRegisterSchema(locale: Locale) {
  return createLoginSchema(locale).extend({
    name: z.string().min(2, t(locale, "validation.nameMin")),
  });
}

export function createVideoSchema(locale: Locale) {
  return z.object({
    youtube_url: z
      .string()
      .url(t(locale, "validation.invalidUrl"))
      .refine((value) => value.includes("youtube.com") || value.includes("youtu.be"), {
        message: t(locale, "validation.youtubeOnly"),
      }),
  });
}

export type LoginSchema = z.infer<ReturnType<typeof createLoginSchema>>;
export type RegisterSchema = z.infer<ReturnType<typeof createRegisterSchema>>;
export type VideoSchema = z.infer<ReturnType<typeof createVideoSchema>>;
