import json

from django.http import JsonResponse

from secure_payload.container import rate_limiter


class PartnerRateLimitMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path == '/api/v1/sandbox/secure-payload' and request.method.upper() == 'POST':
            try:
                payload = json.loads(request.body.decode('utf-8'))
            except Exception:
                payload = None

            if not isinstance(payload, dict) or not payload.get('partner_id'):
                return JsonResponse({'error': 'partner_id is required for rate limiting'}, status=400)

            result = rate_limiter.allow(str(payload['partner_id']))
            if not result.allowed:
                response = JsonResponse(
                    {
                        'error': 'Rate limit exceeded',
                        'partner_id': payload['partner_id'],
                        'retry_after_seconds': round(result.retry_after_seconds, 3),
                    },
                    status=429,
                )
                response['Retry-After'] = f'{max(1, round(result.retry_after_seconds))}'
                return response

        return self.get_response(request)
