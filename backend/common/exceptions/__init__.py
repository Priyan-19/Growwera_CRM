import logging

from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger("apps.exceptions")


def custom_exception_handler(exc, context):
    """Standardized error envelope without leaking internal stack traces."""
    if isinstance(exc, DjangoValidationError):
        details = exc.message_dict if hasattr(exc, "message_dict") else exc.messages
        return Response(
            {"error": {"status_code": status.HTTP_400_BAD_REQUEST, "details": details}},
            status=status.HTTP_400_BAD_REQUEST,
        )

    response = exception_handler(exc, context)
    if response is not None:
        response.data = {
            "error": {
                "status_code": response.status_code,
                "details": response.data,
            }
        }
        return response

    request = context.get("request")
    correlation_id = getattr(request, "correlation_id", "-")
    logger.exception("Unhandled API exception (correlation_id=%s)", correlation_id)
    return Response(
        {
            "error": {
                "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                "details": {"detail": "An unexpected error occurred."},
            }
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
