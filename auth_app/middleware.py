import jwt
from django.conf import settings
from .models import User, TokenBlacklist


class JWTAuthMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.user = None
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')

        if auth_header.startswith('Bearer '):
            token = auth_header.split(' ')[1]

            # ПРОВЕРЯЕМ ЧЁРНЫЙ СПИСОК
            if TokenBlacklist.is_blacklisted(token):
                return self.get_response(request)  # → user = None → 401

            try:
                payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
                user = User.objects.filter(id=payload.get('user_id'), is_active=True).first()
                if user:
                    request.user = user
                    request._cached_user = user  # ← для DRF
            except jwt.PyJWTError:
                pass  # невалидный токен → user = None

        return self.get_response(request)