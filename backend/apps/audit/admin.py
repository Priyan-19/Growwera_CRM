from django.contrib import admin

from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "action", "entity_type", "entity_id", "actor_email")
    list_filter = ("action", "entity_type")
    search_fields = ("actor_email", "entity_id", "action")
    readonly_fields = (
        "id",
        "actor",
        "actor_email",
        "action",
        "entity_type",
        "entity_id",
        "changes",
        "correlation_id",
        "ip_address",
        "created_at",
        "updated_at",
    )
