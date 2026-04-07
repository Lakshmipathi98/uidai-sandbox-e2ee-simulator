from django.urls import path
from secure_payload.views import PublicKeyView, SecurePayloadView, HealthView

urlpatterns = [
    path('api/v1/health', HealthView.as_view(), name='health'),
    path('api/v1/keys/public', PublicKeyView.as_view(), name='public-key'),
    path('api/v1/sandbox/secure-payload', SecurePayloadView.as_view(), name='secure-payload'),
]
