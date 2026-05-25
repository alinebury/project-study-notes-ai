import { getCurrentLocale, translate, translateApiMessage } from "@/lib/i18n";

export type ApiEnvelope<T> = {
  message: string;
  data: T;
};

export type AuthUser = {
  id: string;
  name: string;
  email: string;
  created_at: string;
};

export type AuthResponse = {
  access_token: string;
  token_type: string;
  user: AuthUser;
};

export type Summary = {
  id: string;
  video_id: string;
  summary: string;
  cornell_questions: string[];
  cornell_notes: string[];
  final_summary: string;
  topics: string[];
  created_at: string;
};

export type Video = {
  id: string;
  user_id: string;
  youtube_url: string;
  title: string;
  status: "processing" | "completed" | "failed";
  thumbnail_url: string | null;
  duration_seconds: number | null;
  created_at: string;
  summary: Summary | null;
};

export type VideoList = {
  items: Video[];
};

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(options.headers ?? {}),
    },
    cache: "no-store",
  });

  if (!response.ok) {
    const errorBody = await response.json().catch(() => ({ detail: translate(getCurrentLocale(), "api.unexpectedError") }));
    const rawMessage = errorBody.detail ?? errorBody.message ?? translate(getCurrentLocale(), "api.requestFailed");
    throw new Error(translateApiMessage(rawMessage, getCurrentLocale()));
  }

  const payload = (await response.json()) as ApiEnvelope<T>;
  return payload.data;
}

export async function register(payload: { name: string; email: string; password: string }) {
  return request<AuthResponse>("/auth/register", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function login(payload: { email: string; password: string }) {
  return request<AuthResponse>("/auth/login", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function fetchVideos(token: string) {
  return request<VideoList>("/videos", {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
}

export async function createVideo(token: string, payload: { youtube_url: string }) {
  return request<Video>("/videos", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify(payload),
  });
}

export async function fetchSummary(token: string, videoId: string) {
  return request<Summary>(`/summaries/${videoId}`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
}

export async function deleteVideo(token: string, videoId: string) {
  return request<{ success: boolean }>(`/videos/${videoId}`, {
    method: "DELETE",
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
}
