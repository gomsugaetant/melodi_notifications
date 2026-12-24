import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

from core.tasks.registry import TaskRegistry
from modules.melodi_notifications.services.notification_service import NotificationService
from modules.melodi_notifications.tasks.notification_tasks import register_notification_tasks


class TestNotificationTasks(unittest.IsolatedAsyncioTestCase):
    async def test_notify_many_dispatches_to_task_manager_over_threshold(self):
        app = SimpleNamespace()
        app.task_manager = MagicMock()
        app.task_manager.dispatch = AsyncMock(return_value="task_notif_bulk_1")
        module = SimpleNamespace(app=app)

        svc = NotificationService(module)
        user_ids = [f"u-{i}" for i in range(60)]
        res = await svc.notify_many({"user_ids": user_ids, "title": "Annonce", "message": "Hello"})

        self.assertTrue(res["success"])
        self.assertTrue(res["queued"])
        self.assertEqual(res["task_id"], "task_notif_bulk_1")
        self.assertEqual(res["target_count"], 60)
        app.task_manager.dispatch.assert_awaited_once()

    async def test_register_notification_task(self):
        fake_svc = MagicMock()
        fake_svc.notify_many = AsyncMock(return_value={"success": True, "created_count": 3})
        module = SimpleNamespace(notification_service=fake_svc)

        register_notification_tasks(module)
        task_def = TaskRegistry.get_instance().get("melodi_notifications.notify_many")
        self.assertIsNotNone(task_def)

        res = await task_def.func(payload={"user_ids": ["1", "2", "3"], "title": "Hi"})
        self.assertTrue(res["success"])
        called_payload = fake_svc.notify_many.call_args[0][0]
        self.assertTrue(called_payload.get("_from_task"))


if __name__ == "__main__":
    unittest.main()
