from django.db import transaction

from .models import Contact


class ContactService:
    @staticmethod
    @transaction.atomic
    def create_contact(**data) -> Contact:
        if data.get("is_primary"):
            Contact.objects.filter(customer=data["customer"], is_primary=True).update(
                is_primary=False
            )
        return Contact.objects.create(**data)

    @staticmethod
    @transaction.atomic
    def update_contact(contact: Contact, **data) -> Contact:
        if data.get("is_primary"):
            Contact.objects.filter(customer=contact.customer, is_primary=True).exclude(
                pk=contact.pk
            ).update(is_primary=False)
        for k, v in data.items():
            setattr(contact, k, v)
        contact.save()
        return contact
