from rest_framework import generics, status
from rest_framework.response import Response

from common.permissions import HasModulePermission

from .models import Contact
from .serializers import ContactSerializer
from .services import ContactService


class ContactListCreateView(generics.ListCreateAPIView):
    queryset = Contact.objects.filter(is_archived=False).select_related("customer")
    serializer_class = ContactSerializer
    filterset_fields = ["customer", "is_primary"]
    search_fields = ["first_name", "last_name", "email", "phone"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("customers.view")()]
        return [HasModulePermission("customers.manage")()]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        contact = ContactService.create_contact(**serializer.validated_data)
        return Response(ContactSerializer(contact).data, status=status.HTTP_201_CREATED)


class ContactDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Contact.objects.filter(is_archived=False).select_related("customer")
    serializer_class = ContactSerializer
    http_method_names = ["get", "patch", "delete", "head", "options"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [HasModulePermission("customers.view")()]
        return [HasModulePermission("customers.manage")()]

    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        contact = ContactService.update_contact(instance, **serializer.validated_data)
        return Response(ContactSerializer(contact).data, status=status.HTTP_200_OK)

    def perform_destroy(self, instance):
        instance.archive()
