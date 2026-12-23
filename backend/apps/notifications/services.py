import logging
from typing import Iterable

from apps.company.models import CompanySettings
from apps.users.models import User, UserRoleChoices

from .models import Notification, NotificationTypeChoices

logger = logging.getLogger("apps.notifications")


class NotificationService:
    """Centralized, fault-tolerant service for creating in-app and push-ready notifications."""

    @staticmethod
    def _is_enabled(notification_type: str) -> bool:
        try:
            settings_obj = CompanySettings.objects.first()
            if not settings_obj or not isinstance(settings_obj.notification_preferences, dict):
                return True
            pref = settings_obj.notification_preferences.get(notification_type)
            if pref is False:
                return False
        except Exception:
            pass
        return True

    @classmethod
    def notify(
        cls,
        recipient,
        *,
        title: str,
        message: str,
        notification_type: str = NotificationTypeChoices.SYSTEM,
        related_entity_type: str = "",
        related_entity_id: str = "",
        actor=None,
    ) -> Notification | None:
        if recipient is None or not getattr(recipient, "is_active", True):
            return None
        if actor is not None and getattr(actor, "id", None) == getattr(recipient, "id", None):
            return None
        if not cls._is_enabled(notification_type):
            return None
        try:
            return Notification.objects.create(
                recipient=recipient,
                title=title[:255],
                message=message,
                notification_type=notification_type,
                related_entity_type=related_entity_type[:64],
                related_entity_id=str(related_entity_id)[:64] if related_entity_id else "",
            )
        except Exception:
            logger.exception("Failed creating notification %s for user %s", notification_type, getattr(recipient, "id", None))
            return None

    @classmethod
    def notify_many(
        cls,
        recipients: Iterable,
        *,
        title: str,
        message: str,
        notification_type: str = NotificationTypeChoices.SYSTEM,
        related_entity_type: str = "",
        related_entity_id: str = "",
        actor=None,
    ) -> list[Notification]:
        created = []
        seen_ids = set()
        for user in recipients:
            if user is None:
                continue
            uid = getattr(user, "id", None)
            if uid in seen_ids:
                continue
            seen_ids.add(uid)
            notif = cls.notify(
                user,
                title=title,
                message=message,
                notification_type=notification_type,
                related_entity_type=related_entity_type,
                related_entity_id=related_entity_id,
                actor=actor,
            )
            if notif is not None:
                created.append(notif)
        return created

    @classmethod
    def notify_roles(
        cls,
        roles: Iterable[str] = (UserRoleChoices.OWNER, UserRoleChoices.ADMIN),
        *,
        title: str,
        message: str,
        notification_type: str = NotificationTypeChoices.SYSTEM,
        related_entity_type: str = "",
        related_entity_id: str = "",
        actor=None,
    ) -> list[Notification]:
        users = User.objects.filter(role__in=list(roles), is_active=True)
        return cls.notify_many(
            users,
            title=title,
            message=message,
            notification_type=notification_type,
            related_entity_type=related_entity_type,
            related_entity_id=related_entity_id,
            actor=actor,
        )
