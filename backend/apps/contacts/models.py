from django.db import models

from apps.customers.models import Customer
from common.models import ArchivableModel


class Contact(ArchivableModel):
    customer = models.ForeignKey(
        Customer, on_delete=models.CASCADE, related_name="contacts"
    )
    first_name = models.CharField(max_length=120)
    last_name = models.CharField(max_length=120, blank=True, default="")
    email = models.EmailField(blank=True, default="", db_index=True)
    phone = models.CharField(max_length=40, blank=True, default="")
    designation = models.CharField(max_length=120, blank=True, default="")
    is_primary = models.BooleanField(default=False)
    notes = models.TextField(blank=True, default="")

    class Meta:
        db_table = "contacts"
        ordering = ["-is_primary", "first_name"]

    def __str__(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()
