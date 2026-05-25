"use client";

import { useMemo } from "react";

import { dictionaries, type TranslationKey } from "@/lib/i18n/translations";
import { useLocaleStore, type Locale } from "@/lib/store/locale-store";

const apiMessageKeyMap: Record<string, TranslationKey> = {
  "Não autenticado": "api.notAuthenticated",
  "Not authenticated": "api.notAuthenticated",
  "Token inválido": "api.invalidToken",
  "Invalid token": "api.invalidToken",
  "Usuário não encontrado": "api.userNotFound",
  "User not found": "api.userNotFound",
  "E-mail já cadastrado": "api.emailAlreadyRegistered",
  "Email already registered": "api.emailAlreadyRegistered",
  "Credenciais inválidas": "api.invalidCredentials",
  "Invalid credentials": "api.invalidCredentials",
  "URL do YouTube inválida": "api.invalidYoutubeUrl",
  "Invalid YouTube URL": "api.invalidYoutubeUrl",
  "Apenas URLs do YouTube são suportadas": "api.youtubeOnly",
  "Only YouTube URLs are supported": "api.youtubeOnly",
  "Vídeo não encontrado": "api.videoNotFound",
  "Video not found": "api.videoNotFound",
  "Resumo não encontrado": "api.summaryNotFound",
  "Summary not found": "api.summaryNotFound",
  "Você não tem permissão para excluir este vídeo": "api.noPermissionDeleteVideo",
  "You do not have permission to delete this video": "api.noPermissionDeleteVideo",
  "Erro interno ao excluir vídeo": "api.internalDeleteVideo",
  "Internal error while deleting video": "api.internalDeleteVideo",
  "Conflito ao excluir vídeo": "api.deleteVideoConflict",
  "Video deletion conflict": "api.deleteVideoConflict",
  "Erro inesperado": "api.unexpectedError",
  "Unexpected error": "api.unexpectedError",
  "Falha na requisição": "api.requestFailed",
  "Request failed": "api.requestFailed",
};

export function translate(locale: Locale, key: TranslationKey, params?: Record<string, string | number>) {
  let text = dictionaries[locale][key] ?? dictionaries["pt-BR"][key];

  if (!params) {
    return text;
  }

  for (const [paramKey, value] of Object.entries(params)) {
    text = text.replaceAll(`{${paramKey}}`, String(value));
  }

  return text;
}

export function translateApiMessage(message: string, locale: Locale) {
  const key = apiMessageKeyMap[message];
  return key ? translate(locale, key) : message;
}

export function getCurrentLocale() {
  return useLocaleStore.getState().locale;
}

export function useI18n() {
  const { locale, setLocale } = useLocaleStore();

  const t = useMemo(
    () => (key: TranslationKey, params?: Record<string, string | number>) => translate(locale, key, params),
    [locale],
  );

  return {
    locale,
    setLocale,
    t,
  };
}
