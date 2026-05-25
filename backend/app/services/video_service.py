import logging
import re
import json
from urllib.parse import parse_qs, urlparse

import httpx
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import Summary, Video, VideoStatus
from app.repositories.summary_repository import SummaryRepository
from app.repositories.video_repository import VideoRepository
from app.schemas.video import CreateVideoRequest


logger = logging.getLogger(__name__)
YOUTUBE_LENGTH_SECONDS_RE = re.compile(r'"lengthSeconds":"(?P<seconds>\d+)"')
YOUTUBE_APPROX_DURATION_RE = re.compile(r'"approxDurationMs":"(?P<milliseconds>\d+)"')


def _debug_print(step: str, **values: object) -> None:
    print(f"[video_service] {step}: {values}", flush=True)


class VideoService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.settings = get_settings()
        self.videos = VideoRepository(db)
        self.summaries = SummaryRepository(db)

    def _extract_video_id(self, youtube_url: str) -> str:
        _debug_print("extract_video_id.input", youtube_url=youtube_url)
        parsed = urlparse(youtube_url)
        if parsed.netloc == "youtu.be":
            extracted = parsed.path.strip("/")
            _debug_print("extract_video_id.return", strategy="short_url", video_id=extracted)
            return extracted

        query_video_id = parse_qs(parsed.query).get("v", [""])[0]
        if query_video_id:
            _debug_print("extract_video_id.return", strategy="query_param", video_id=query_video_id)
            return query_video_id

        _debug_print("extract_video_id.error", reason="youtube_url_sem_parametro_v", youtube_url=youtube_url)
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="URL do YouTube inválida")

    def _build_mock_summary(self, video_id: str) -> dict:
        subject = f"Video {video_id[:6].upper()}"
        generated = {
            "title": f"{subject} - AI Study Session",
            "summary": (
                f"{subject} explora fundamentos práticos sobre estudo assistido por IA, "
                "com foco em retenção, organização e revisão estruturada."
            ),
            "cornell_questions": [
                "Quais problemas centrais o vídeo resolve?",
                "Como a abordagem pode ser aplicada na rotina de estudos?",
                "Quais conceitos merecem revisão posterior?",
            ],
            "cornell_notes": [
                "O fluxo ideal divide captura, síntese e revisão em etapas pequenas e repetíveis.",
                "O vídeo sugere organizar o material em tópicos e perguntas-chave para reforçar memorização.",
                "A revisão orientada por IA reduz atrito para transformar vídeo em nota acionável.",
            ],
            "final_summary": (
                "Use a IA para transformar vídeos em notas Cornell objetivas, priorizando clareza, "
                "tópicos e perguntas de revisão."
            ),
            "topics": [
                "Captura de conhecimento",
                "Método Cornell",
                "Revisão inteligente",
            ],
            "thumbnail_url": f"https://img.youtube.com/vi/{video_id}/hqdefault.jpg",
        }
        _debug_print(
            "build_mock_summary.return",
            video_id=video_id,
            title=generated["title"],
            topics_count=len(generated["topics"]),
            questions_count=len(generated["cornell_questions"]),
            notes_count=len(generated["cornell_notes"]),
        )
        return generated

    def _extract_json_object(self, content: str) -> dict:
        cleaned = content.strip()
        if cleaned.startswith("```"):
            lines = cleaned.splitlines()
            if lines and lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            cleaned = "\n".join(lines).strip()

        parsed = json.loads(cleaned)
        if not isinstance(parsed, dict):
            raise ValueError("A resposta da IA não retornou um objeto JSON")

        return parsed

    def _normalize_generated_summary(self, data: dict, video_id: str, video_title: str) -> dict:
        def as_text(value: object, fallback: str) -> str:
            if isinstance(value, str) and value.strip():
                return value.strip()
            return fallback

        def as_list(value: object, fallback: list[str]) -> list[str]:
            if isinstance(value, list):
                normalized = [item.strip() for item in value if isinstance(item, str) and item.strip()]
                if normalized:
                    return normalized
            return fallback

        fallback = self._build_mock_summary(video_id)
        normalized = {
            "title": as_text(data.get("title"), video_title or fallback["title"]),
            "summary": as_text(data.get("summary"), fallback["summary"]),
            "cornell_questions": as_list(data.get("cornell_questions"), fallback["cornell_questions"]),
            "cornell_notes": as_list(data.get("cornell_notes"), fallback["cornell_notes"]),
            "final_summary": as_text(data.get("final_summary"), fallback["final_summary"]),
            "topics": as_list(data.get("topics"), fallback["topics"]),
            "thumbnail_url": fallback["thumbnail_url"],
        }
        _debug_print(
            "normalize_generated_summary.return",
            video_id=video_id,
            title=normalized["title"],
            questions_count=len(normalized["cornell_questions"]),
            notes_count=len(normalized["cornell_notes"]),
            topics_count=len(normalized["topics"]),
        )
        return normalized

    def _generate_summary(self, youtube_url: str, video_id: str, video_title: str) -> dict:
        _debug_print(
            "generate_summary.input",
            youtube_url=youtube_url,
            video_id=video_id,
            video_title=video_title,
            use_mock_pipeline=self.settings.use_mock_pipeline,
            has_openrouter_api_key=bool(self.settings.openrouter_api_key),
            model=self.settings.openrouter_model,
        )
        if self.settings.use_mock_pipeline:
            _debug_print("generate_summary.fallback_mock", reason="use_mock_pipeline_true", video_id=video_id)
            return self._build_mock_summary(video_id)

        if not self.settings.openrouter_api_key:
            logger.warning("Chave do OpenRouter ausente; fallback para mock", extra={"video_id": video_id})
            _debug_print("generate_summary.fallback_mock", reason="openrouter_api_key_ausente", video_id=video_id)
            return self._build_mock_summary(video_id)

        request_payload = {
            "model": self.settings.openrouter_model,
            "temperature": 0.3,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "Você é o Study Notes AI. Responda apenas com JSON válido. "
                        "Você deve fazer a transcrição completa do vídeo. "
                        "Baseie-se apenas no título e metadados fornecidos, sem inventar detalhes específicos. "
                        "Gere um guia de estudo útil no idioma original do vídeo com as chaves: "
                        "title, summary, cornell_questions, cornell_notes, final_summary, topics."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Título do vídeo: {video_title}\n"
                        f"URL do vídeo: {youtube_url}\n"
                        f"ID do vídeo: {video_id}\n"
                        "Retorne JSON com:\n"
                        "- title: título do estudo\n"
                        "- summary: explicação resumida\n"
                        "- cornell_questions: 3 perguntas\n"
                        "- cornell_notes: 3 notas objetivas\n"
                        "- final_summary: síntese final\n"
                        "- topics: 3 tópicos"
                    ),
                },
            ],
        }
        _debug_print(
            "generate_summary.openrouter_request",
            video_id=video_id,
            model=self.settings.openrouter_model,
            payload=request_payload,
        )

        try:
            response = httpx.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.settings.openrouter_api_key}",
                    "Content-Type": "application/json",
                },
                json=request_payload,
                timeout=60.0,
            )
            _debug_print(
                "generate_summary.openrouter_response",
                video_id=video_id,
                status_code=response.status_code,
                response_text=response.text[:1200],
            )
            response.raise_for_status()
            response_payload = response.json()
            content = response_payload["choices"][0]["message"]["content"]
            _debug_print(
                "generate_summary.openrouter_content",
                video_id=video_id,
                content_preview=content[:1200] if isinstance(content, str) else content,
            )
            parsed = self._extract_json_object(content)
            return self._normalize_generated_summary(parsed, video_id, video_title)
        except (httpx.HTTPError, KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
            _debug_print(
                "generate_summary.error",
                video_id=video_id,
                error_type=type(exc).__name__,
                error_message=str(exc),
            )
            logger.exception("Falha ao gerar resumo com OpenRouter", extra={"video_id": video_id, "model": self.settings.openrouter_model})
            raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Falha ao gerar resumo com IA") from exc

    def _fetch_youtube_title(self, youtube_url: str, video_id: str) -> str | None:
        oembed_url = "https://www.youtube.com/oembed"
        _debug_print(
            "fetch_youtube_title.input",
            youtube_url=youtube_url,
            video_id=video_id,
            oembed_url=oembed_url,
        )
        logger.info(
            "Iniciando busca do título do YouTube",
            extra={
                "video_id": video_id,
                "youtube_url": youtube_url,
                "provider": "youtube_oembed",
            },
        )
        try:
            response = httpx.get(
                oembed_url,
                params={"url": youtube_url, "format": "json"},
                timeout=5.0,
            )
            _debug_print(
                "fetch_youtube_title.response",
                video_id=video_id,
                status_code=response.status_code,
                response_text=response.text[:500],
            )
            logger.info(
                "Resposta recebida do YouTube oEmbed",
                extra={
                    "video_id": video_id,
                    "status_code": response.status_code,
                },
            )
            response.raise_for_status()
            payload = response.json()
        except httpx.HTTPError:
            _debug_print("fetch_youtube_title.error", video_id=video_id, youtube_url=youtube_url)
            logger.warning(
                "Não foi possível buscar o título do YouTube",
                extra={"video_id": video_id, "youtube_url": youtube_url},
                exc_info=True,
            )
            return None

        title = payload.get("title")
        resolved_title = title.strip() if isinstance(title, str) and title.strip() else None
        _debug_print(
            "fetch_youtube_title.return",
            video_id=video_id,
            raw_title=title,
            resolved_title=resolved_title,
        )
        logger.info(
            "Título do YouTube processado",
            extra={
                "video_id": video_id,
                "title_found": bool(isinstance(title, str) and title.strip()),
            },
        )
        return resolved_title

    def _fetch_youtube_duration(self, youtube_url: str, video_id: str) -> int | None:
        watch_url = f"https://www.youtube.com/watch?v={video_id}"
        _debug_print(
            "fetch_youtube_duration.input",
            youtube_url=youtube_url,
            video_id=video_id,
            watch_url=watch_url,
        )
        try:
            response = httpx.get(
                watch_url,
                headers={
                    "User-Agent": (
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/136.0.0.0 Safari/537.36"
                    ),
                    "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
                },
                timeout=10.0,
            )
            _debug_print(
                "fetch_youtube_duration.response",
                video_id=video_id,
                status_code=response.status_code,
                response_text=response.text[:500],
            )
            response.raise_for_status()
        except httpx.HTTPError:
            _debug_print("fetch_youtube_duration.error", video_id=video_id, youtube_url=youtube_url)
            logger.warning(
                "Não foi possível buscar a duração do YouTube",
                extra={"video_id": video_id, "youtube_url": youtube_url},
                exc_info=True,
            )
            return None

        length_seconds_match = YOUTUBE_LENGTH_SECONDS_RE.search(response.text)
        if length_seconds_match:
            duration_seconds = int(length_seconds_match.group("seconds"))
            _debug_print("fetch_youtube_duration.return", video_id=video_id, duration_seconds=duration_seconds, source="lengthSeconds")
            return duration_seconds

        approx_duration_match = YOUTUBE_APPROX_DURATION_RE.search(response.text)
        if approx_duration_match:
            duration_seconds = int(int(approx_duration_match.group("milliseconds")) / 1000)
            _debug_print("fetch_youtube_duration.return", video_id=video_id, duration_seconds=duration_seconds, source="approxDurationMs")
            return duration_seconds

        _debug_print("fetch_youtube_duration.return", video_id=video_id, duration_seconds=None, source="not_found")
        return None

    def create_video(self, user_id: str, payload: CreateVideoRequest) -> Video:
        _debug_print("create_video.input", user_id=user_id, youtube_url=payload.youtube_url)
        video_id = self._extract_video_id(payload.youtube_url)
        _debug_print(
            "create_video.settings",
            user_id=user_id,
            video_id=video_id,
            use_mock_pipeline=self.settings.use_mock_pipeline,
            openrouter_model=self.settings.openrouter_model,
            has_openrouter_api_key=bool(self.settings.openrouter_api_key),
        )
        logger.info(
            "Iniciando geração de resumo para vídeo",
            extra={
                "user_id": user_id,
                "video_id": video_id,
                "youtube_url": payload.youtube_url,
                "use_mock_pipeline": self.settings.use_mock_pipeline,
                "openrouter_model": self.settings.openrouter_model,
                "has_openrouter_api_key": bool(self.settings.openrouter_api_key),
            },
        )
        if self.settings.use_mock_pipeline:
            logger.warning(
                "Fluxo mock ativo; requisição real para IA não será executada",
                extra={
                    "user_id": user_id,
                    "video_id": video_id,
                    "openrouter_model": self.settings.openrouter_model,
                },
            )

        youtube_title = self._fetch_youtube_title(payload.youtube_url, video_id)
        duration_seconds = self._fetch_youtube_duration(payload.youtube_url, video_id)
        title_hint = youtube_title or f"Video {video_id[:6].upper()} - AI Study Session"
        generated = self._generate_summary(payload.youtube_url, video_id, title_hint)
        video_title = youtube_title or generated["title"]
        _debug_print(
            "create_video.generated_values",
            video_id=video_id,
            generated_title=generated["title"],
            resolved_video_title=video_title,
            thumbnail_url=generated["thumbnail_url"],
            duration_seconds=duration_seconds,
        )

        video = Video(
            user_id=user_id,
            youtube_url=payload.youtube_url,
            title=video_title,
            status=VideoStatus.COMPLETED,
            thumbnail_url=generated["thumbnail_url"],
            duration_seconds=duration_seconds,
        )
        _debug_print(
            "create_video.video_before_persist",
            user_id=video.user_id,
            youtube_url=video.youtube_url,
            title=video.title,
            status=video.status.value,
            thumbnail_url=video.thumbnail_url,
            duration_seconds=video.duration_seconds,
        )
        created_video = self.videos.create(video)
        _debug_print(
            "create_video.video_created",
            created_video_id=created_video.id,
            title=getattr(created_video, "title", None),
        )

        summary = Summary(
            video_id=created_video.id,
            summary=generated["summary"],
            cornell_questions=generated["cornell_questions"],
            cornell_notes=generated["cornell_notes"],
            final_summary=generated["final_summary"],
            topics=generated["topics"],
        )
        _debug_print(
            "create_video.summary_before_persist",
            video_id=summary.video_id,
            summary_preview=summary.summary[:120],
            questions_count=len(summary.cornell_questions),
            notes_count=len(summary.cornell_notes),
            topics_count=len(summary.topics),
        )
        self.summaries.create(summary)
        self.db.refresh(created_video)
        logger.info(
            "Resumo persistido com sucesso",
            extra={
                "user_id": user_id,
                "video_id": created_video.id,
                "status": VideoStatus.COMPLETED.value,
                "used_mock_pipeline": self.settings.use_mock_pipeline,
            },
        )
        hydrated_video = self.videos.get_by_id_for_user(created_video.id, user_id) or created_video
        _debug_print(
            "create_video.return",
            created_video_id=getattr(hydrated_video, "id", None),
            title=getattr(hydrated_video, "title", None),
            has_summary=bool(getattr(hydrated_video, "summary", None)),
        )
        return hydrated_video

    def list_videos(self, user_id: str) -> list[Video]:
        return self.videos.list_by_user(user_id)

    def get_summary(self, user_id: str, video_id: str) -> Summary:
        video = self.videos.get_by_id_for_user(video_id, user_id)
        if video is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vídeo não encontrado")

        summary = self.summaries.get_by_video_id(video_id)
        if summary is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resumo não encontrado")

        return summary

    def delete_video(self, user_id: str, video_id: str) -> None:
        logger.info("Solicitação de exclusão de vídeo recebida", extra={"video_id": video_id, "user_id": user_id})
        video = self.videos.get_by_id(video_id)
        if video is None:
            logger.warning("Falha na exclusão porque o vídeo não foi encontrado", extra={"video_id": video_id, "user_id": user_id})
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vídeo não encontrado")

        if video.user_id != user_id:
            logger.warning("Exclusão de vídeo negada para o usuário", extra={"video_id": video_id, "user_id": user_id, "owner_id": video.user_id})
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Você não tem permissão para excluir este vídeo",
            )

        try:
            deleted = self.videos.delete(video)
        except HTTPException:
            raise
        except Exception as exc:
            logger.exception("Erro inesperado ao excluir vídeo", extra={"video_id": video_id, "user_id": user_id})
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Erro interno ao excluir vídeo",
            ) from exc

        if not deleted:
            logger.warning("Conflito ao excluir vídeo", extra={"video_id": video_id, "user_id": user_id})
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Conflito ao excluir vídeo")

        logger.info("Vídeo excluído com sucesso", extra={"video_id": video_id, "user_id": user_id})
