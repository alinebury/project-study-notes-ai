"use client";

import { useState } from "react";
import { LoaderCircle, Trash2 } from "lucide-react";

import { ConfirmDeleteModal } from "@/components/videos/confirm-delete-modal";
import { Button } from "@/components/ui/button";
import { useI18n } from "@/lib/i18n";
import { useDeleteVideo } from "@/lib/hooks/use-delete-video";
import { cn } from "@/lib/utils";
import styles from "./delete-video-button.module.css";

type DeleteVideoButtonProps = {
  token?: string;
  videoId: string;
  videoTitle: string;
  variant?: "icon" | "button";
  className?: string;
  onDeleted?: () => void;
};

export function DeleteVideoButton({
  token,
  videoId,
  videoTitle,
  variant = "icon",
  className,
  onDeleted,
}: DeleteVideoButtonProps) {
  const [open, setOpen] = useState(false);
  const { t } = useI18n();
  const { deleteVideo, isDeleting } = useDeleteVideo({
    token,
    onSuccess: () => {
      setOpen(false);
      onDeleted?.();
    },
  });

  const label = t("common.deleteVideo");

  return (
    <>
      <Button
        aria-haspopup="dialog"
        aria-label={t("delete.buttonAria", { title: videoTitle })}
        className={cn(styles.trigger, variant === "button" && styles.triggerButton, className)}
        onClick={() => setOpen(true)}
        size={variant === "icon" ? "icon" : "default"}
        type="button"
        variant="secondary"
        disabled={!token || isDeleting}
      >
        {isDeleting ? <LoaderCircle className={styles.spinner} /> : <Trash2 className={styles.icon} />}
        {variant === "button" ? label : null}
      </Button>

      <ConfirmDeleteModal
        open={open}
        isLoading={isDeleting}
        onClose={() => {
          if (!isDeleting) {
            setOpen(false);
          }
        }}
        onConfirm={() => deleteVideo(videoId)}
      />
    </>
  );
}
