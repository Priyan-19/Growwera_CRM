from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models.deletion import ProtectedError

from apps.audit.services import AuditService

from .models import Permission, Role, RolePermission, UserRole, UserRoleChoices

User = get_user_model()


class UserService:
    @staticmethod
    @transaction.atomic
    def create_user(
        *,
        email: str,
        full_name: str,
        password: str,
        role: str = UserRoleChoices.ADMIN,
        actor=None,
        request=None,
    ) -> User:
        user = User.objects.create_user(
            email=email,
            full_name=full_name,
            password=password,
            role=role,
        )
        AuditService.record(
            action="USER_CREATED",
            entity_type="User",
            entity_id=str(user.id),
            actor=actor,
            changes={"email": user.email, "role": user.role},
            request=request,
        )
        return user

    @staticmethod
    @transaction.atomic
    def update_user(user: User, *, actor=None, request=None, **fields) -> User:
        allowed = {"full_name", "role", "is_active"}
        updated_fields = []
        changes = {}
        for key, value in fields.items():
            if key in allowed and value is not None and getattr(user, key) != value:
                changes[key] = {"from": getattr(user, key), "to": value}
                setattr(user, key, value)
                updated_fields.append(key)
        if updated_fields:
            user.save(update_fields=[*updated_fields, "updated_at"])
            action = (
                "USER_DEACTIVATED"
                if changes.get("is_active", {}).get("to") is False
                else "USER_UPDATED"
            )
            AuditService.record(
                action=action,
                entity_type="User",
                entity_id=str(user.id),
                actor=actor,
                changes=changes,
                request=request,
            )
        return user

    @staticmethod
    @transaction.atomic
    def delete_user(user: User, *, actor=None, request=None) -> None:
        if actor and user.id == actor.id:
            raise ValidationError("You cannot delete your own account.")
        if user.is_active:
            raise ValidationError("Deactivate the user before deleting.")
        user_id = str(user.id)
        email = user.email
        role = user.role
        if actor:
            user.notes.update(author=actor)
            user.created_tickets.update(created_by=actor)
            user.ticket_messages.update(sender=actor)
            user.uploaded_documents.update(uploaded_by=actor)
            user.lead_conversions.update(converted_by=actor)
            user.created_tasks.update(creator=actor)
            user.task_comments.update(author=actor)
            user.time_entries.update(user=actor)
        try:
            user.delete()
        except ProtectedError as exc:
            raise ValidationError(
                "Cannot delete user because they are referenced by existing records."
            ) from exc
        AuditService.record(
            action="USER_DELETED",
            entity_type="User",
            entity_id=user_id,
            actor=actor,
            changes={"email": email, "role": role},
            request=request,
        )

    @staticmethod
    @transaction.atomic
    def create_role(*, name: str, description: str = "", permission_ids=None, actor=None, request=None) -> Role:
        role = Role.objects.create(name=name, description=description)
        if permission_ids:
            perms = Permission.objects.filter(id__in=permission_ids)
            RolePermission.objects.bulk_create(
                [RolePermission(role=role, permission=p) for p in perms]
            )
        AuditService.record(
            action="ROLE_CREATED",
            entity_type="Role",
            entity_id=str(role.id),
            actor=actor,
            changes={"name": role.name},
            request=request,
        )
        return role

    @staticmethod
    @transaction.atomic
    def update_role(role: Role, *, name=None, description=None, permission_ids=None, actor=None, request=None) -> Role:
        if name is not None:
            role.name = name
        if description is not None:
            role.description = description
        role.save()
        if permission_ids is not None:
            RolePermission.objects.filter(role=role).delete()
            perms = Permission.objects.filter(id__in=permission_ids)
            RolePermission.objects.bulk_create(
                [RolePermission(role=role, permission=p) for p in perms]
            )
        AuditService.record(
            action="ROLE_UPDATED",
            entity_type="Role",
            entity_id=str(role.id),
            actor=actor,
            changes={"name": role.name},
            request=request,
        )
        return role

    @staticmethod
    @transaction.atomic
    def set_user_roles(user: User, *, role_ids: list, actor=None, request=None) -> User:
        UserRole.objects.filter(user=user).delete()
        roles = Role.objects.filter(id__in=role_ids)
        UserRole.objects.bulk_create([UserRole(user=user, role=r) for r in roles])
        AuditService.record(
            action="USER_ROLES_UPDATED",
            entity_type="User",
            entity_id=str(user.id),
            actor=actor,
            changes={"roles": [r.name for r in roles]},
            request=request,
        )
        return user
