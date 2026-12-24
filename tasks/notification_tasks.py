from __future__ import annotations

import logging
from typing import Any

from core.tasks.registry import task

logger = logging.getLogger("melodi_notifications.tasks")


def register_notification_tasks(module: Any) -> None:
    """Enregistre les tâches de diffusion massive de melodi_notifications."""

    @task("melodi_notifications.notify_many", module="melodi_notifications")
    async def notify_many_task(payload: dict[str, Any]) -> dict[str, Any]:
        svc = getattr(module, "notification_service", None)
        if svc is None:
            logger.error("[melodi_notifications.tasks] NotificationService non initialisé.")
            return {"success": False, "error": "NotificationService non initialisé"}
        run_payload = dict(payload or {})
        run_payload["_from_task"] = True
        return await svc.notify_many(run_payload)
