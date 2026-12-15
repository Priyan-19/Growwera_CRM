from rest_framework import serializers

from .models import Activity, Note, Ticket, TicketMessage


class ActivitySerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source="created_by.full_name", read_only=True)

    class Meta:
        model = Activity
        fields = (
            "id",
            "activity_type",
            "subject",
            "description",
            "activity_at",
            "created_by",
            "created_by_name",
            "lead",
            "customer",
            "deal",
            "project",
            "invoice",
            "created_at",
        )
        read_only_fields = ("id", "created_by", "created_at")


class NoteSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.full_name", read_only=True)

    class Meta:
        model = Note
        fields = ("id", "title", "body", "is_internal", "author", "author_name", "lead", "customer", "project", "created_at")
        read_only_fields = ("id", "author", "created_at")


class TicketMessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.CharField(source="sender.full_name", read_only=True)

    class Meta:
        model = TicketMessage
        fields = ("id", "ticket", "sender", "sender_name", "body", "is_internal", "created_at")
        read_only_fields = ("id", "ticket", "sender", "created_at")


class TicketSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source="customer.name", read_only=True)
    messages = TicketMessageSerializer(many=True, read_only=True)

    class Meta:
        model = Ticket
        fields = (
            "id",
            "ticket_number",
            "customer",
            "customer_name",
            "project",
            "subject",
            "description",
            "priority",
            "status",
            "assigned_to",
            "created_by",
            "messages",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "ticket_number", "created_by", "messages", "created_at", "updated_at")
