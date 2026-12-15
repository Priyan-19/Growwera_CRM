from typing import Any

from .models import AuditLog

REDACTED_KEYS = {"password", "token", "access", "refresh", "secret", "api_key"}


def _sanitize(data: dict[str, Any] | None) -> dict[str, Any]:
    if not data:
        return {}
    cleaned: dict[str, Any] = {}
    for key, value in data.items():
        if any(s in key.lower() for s in REDACTED_KEYS):
            cleaned[key] = "[REDACTED]"
        else:
            cleaned[key] = value
    return cleaned


class AuditService:
    @staticmethod
    def record(
        *,
        action: str,
        entity_type: str,
        entity_id: str = "",
        actor=None,
        actor_email: str = "",
        changes: dict[str, Any] | None = None,
        request=None,
    ) -> AuditLog:
        correlation_id = ""
        ip_address = None
        if request is not None:
            correlation_id = getattr(request, "correlation_id", "")
            xff = request.META.get("HTTP_X_FORWARDED_FOR")
            ip_address = xff.split(",")[0].strip() if xff else request.META.get("REMOTE_ADDR")
            if actor is None and getattr(request, "user", None) and request.user.is_authenticated:
                actor = request.user

        resolved_email = actor_email or (getattr(actor, "email", "") if actor else "")
        return AuditLog.objects.create(
            actor=actor if getattr(actor, "is_authenticated", False) else None,
            actor_email=resolved_email,
            action=action,
            entity_type=entity_type,
            entity_id=str(entity_id) if entity_id else "",
            changes=_sanitize(changes),
            correlation_id=correlation_id,
            ip_address=ip_address,
        )
