from rest_framework_simplejwt.authentication import JWTAuthentication
from strawberry.django.views import GraphQLView


class JWTGraphQLView(GraphQLView):
    """Authenticate Bearer JWT tokens on GraphQL requests just like DRF views."""

    def dispatch(self, request, *args, **kwargs):
        if not getattr(request, "user", None) or not request.user.is_authenticated:
            jwt_auth = JWTAuthentication()
            try:
                auth_result = jwt_auth.authenticate(request)
                if auth_result is not None:
                    request.user, request.auth = auth_result
            except Exception:
                pass
        return super().dispatch(request, *args, **kwargs)
