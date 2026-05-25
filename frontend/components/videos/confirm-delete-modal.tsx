"use client";

import { useEffect, useRef } from "react";
import { createPortal } from "react-dom";
import { LoaderCircle, Trash2 } from "lucide-react";

import { Button } from "@/components/ui/button";
import { useI18n } from "@/lib/i18n";
import styles from "./confirm-delete-modal.module.css";

type ConfirmDeleteModalProps = {
  open: boolean;
  title?: string;
  description?: string;
  confirmLabel?: string;
  cancelLabel?: string;
  isLoading?: boolean;
  onClose: () => void;
  onConfirm: () => void;
};

export function ConfirmDeleteModal({
  open,
  title,
  description,
  confirmLabel,
  cancelLabel,
  isLoading = false,
  onClose,
  onConfirm,
}: ConfirmDeleteModalProps) {
  const { t } = useI18n();
  const cancelButtonRef = useRef<HTMLButtonElement>(null);
  const resolvedTitle = title ?? t("delete.confirmTitle");
  const resolvedDescription = description ?? t("delete.confirmDescription");
  const resolvedConfirmLabel = confirmLabel ?? t("common.deleteVideo");
  const resolvedCancelLabel = cancelLabel ?? t("common.cancel");

  useEffect(() => {
    if (!open) {
      return;
    }

    const previousOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    cancelButtonRef.current?.focus();

    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape" && !isLoading) {
        onClose();
      }
    };

    document.addEventListener("keydown", handleKeyDown);

    return () => {
      document.body.style.overflow = previousOverflow;
      document.removeEventListener("keydown", handleKeyDown);
    };
  }, [isLoading, onClose, open]);

  if (!open || typeof document === "undefined") {
    return null;
  }

  return createPortal(
    <div
      aria-hidden={false}
      className={styles.overlay}
      onMouseDown={() => {
        if (!isLoading) {
          onClose();
        }
      }}
    >
      <div
        aria-describedby="confirm-delete-description"
        aria-labelledby="confirm-delete-title"
        aria-modal="true"
        className={styles.dialog}
        onMouseDown={(event) => event.stopPropagation()}
        role="alertdialog"
      >
        <div className={styles.iconWrap}>
          <Trash2 className={styles.icon} />
        </div>
        <div className={styles.content}>
          <h2 className={styles.title} id="confirm-delete-title">
            {resolvedTitle}
          </h2>
          <p className={styles.description} id="confirm-delete-description">
            {resolvedDescription}
          </p>
        </div>
        <div className={styles.actions}>
          <Button onClick={onClose} ref={cancelButtonRef} type="button" variant="secondary" disabled={isLoading}>
            {resolvedCancelLabel}
          </Button>
          <Button className={styles.confirmButton} onClick={onConfirm} type="button" variant="secondary" disabled={isLoading}>
            {isLoading ? <LoaderCircle className={styles.spinner} /> : <Trash2 className={styles.actionIcon} />}
            {resolvedConfirmLabel}
          </Button>
        </div>
      </div>
    </div>,
    document.body,
  );
}
