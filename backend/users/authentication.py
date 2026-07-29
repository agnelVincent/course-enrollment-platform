from django.conf import settings
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework_simplejwt.exceptions import TokenError

from .models import User

class CookieJWTAuthentication(BaseAuthentication):
    def authenticate(self, request):
        access_token = request.COOKIES.get(settings.AUTH_COOKIE_ACCESS)

        if not access_token:
            return None

        try:
            validated_token = AccessToken(access_token)
        except TokenError as e:
            raise AuthenticationFailed(f' Invalid or expired token... {e}')

        try:
            user = User.objects.get(id = validated_token['user_id'])
        except User.DoesNotExist:
            raise AuthenticationFailed('user not found')

        if not user.is_active:
            raise AuthenticationFailed('user is inactive')

        return (user, validated_token)

        