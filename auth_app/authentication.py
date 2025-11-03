from rest_framework.authentication import BaseAuthentication


class JWTMiddlewareAuthentication(BaseAuthentication):
    """
    Возвращает пользователя, который уже установлен в Django request middleware.
    Это минимальный мост между кастомным middleware и DRF.
    """
    def authenticate(self, request):
        # request._request — оригинальный WSGIRequest, в который middleware записали user
        django_request = getattr(request, '_request', request)
        user = getattr(django_request, 'user', None)
        if user and getattr(user, 'is_active', False):
            return (user, None)
        return None
