"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";

import { deleteVideo, type VideoList } from "@/lib/api/client";
import { useI18n } from "@/lib/i18n";
import { useReviewStore } from "@/lib/store/review-store";

type UseDeleteVideoOptions = {
  token?: string;
  onSuccess?: () => void;
};

type DeleteVideoVariables = {
  videoId: string;
};

type DeleteVideoContext = {
  previousVideos?: VideoList;
};

export function useDeleteVideo({ token, onSuccess }: UseDeleteVideoOptions) {
  const queryClient = useQueryClient();
  const { t } = useI18n();
  const { currentReviewVideoId, clearCurrentReviewVideoId } = useReviewStore();

  const mutation = useMutation({
    mutationFn: async ({ videoId }: DeleteVideoVariables) => {
      if (!token) {
        throw new Error(t("delete.sessionExpired"));
      }

      return deleteVideo(token, videoId);
    },
    onMutate: async ({ videoId }) => {
      if (!token) {
        return {};
      }

      await queryClient.cancelQueries({ queryKey: ["videos", token] });

      const previousVideos = queryClient.getQueryData<VideoList>(["videos", token]);
      queryClient.setQueryData<VideoList>(["videos", token], (current) => {
        if (!current) {
          return current;
        }

        return {
          ...current,
          items: current.items.filter((video) => video.id !== videoId),
        };
      });

      return { previousVideos };
    },
    onError: (error: Error, _variables, context: DeleteVideoContext | undefined) => {
      if (token && context?.previousVideos) {
        queryClient.setQueryData(["videos", token], context.previousVideos);
      }

      toast.error(error.message || t("delete.failure"));
    },
    onSuccess: (_data, { videoId }) => {
      if (token) {
        queryClient.removeQueries({ queryKey: ["summary", token, videoId] });
      }
      if (currentReviewVideoId === videoId) {
        clearCurrentReviewVideoId();
      }

      toast.success(t("delete.success"));
      onSuccess?.();
    },
    onSettled: async (_data, _error, { videoId }) => {
      if (!token) {
        return;
      }

      await queryClient.invalidateQueries({ queryKey: ["videos", token] });
      await queryClient.invalidateQueries({ queryKey: ["summary", token, videoId] });
    },
  });

  return {
    deleteVideo: (videoId: string) => mutation.mutate({ videoId }),
    deleteVideoAsync: (videoId: string) => mutation.mutateAsync({ videoId }),
    isDeleting: mutation.isPending,
  };
}
