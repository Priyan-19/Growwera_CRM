import uuid


class CorrelationIdMiddleware:
    """Attach a per-request correlation ID for structured logging and tracing."""

    HEADER_NAME = "HTTP_X_REQUEST_ID"
    RESPONSE_HEADER = "X-Request-ID"

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        incoming = request.META.get(self.HEADER_NAME, "").strip()
        correlation_id = incoming[:64] if incoming else uuid.uuid4().hex
        request.correlation_id = correlation_id
        response = self.get_response(request)
        response[self.RESPONSE_HEADER] = correlation_id
        return response
