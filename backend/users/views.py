from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken


from .serializers import RegisterSerializer, LoginSerializer, UserSerializer

def set_auth_cookies(response, refresh):

    access = str(refresh.access_token)
    cookie_config = dict(
        httponly = settings.AUTH_COOKIE_HTTP_ONLY,
        secure   = settings.AUTH_COOKIE_SECURE,
        samesite = settings.AUTH_COOKIE_SAMESITE,
        path     = settings.AUTH_COOKIE_PATH,
    )

    response.set_cookie(settings.AUTH_COOKIE_ACCESS,  access, max_age=300,  **cookie_config)

    response.set_cookie(settings.AUTH_COOKIE_REFRESH, str(refresh), max_age=60*60*24*7, **cookie_config)


class RefreshTokenView(APIView):

    permission_classes = [AllowAny]
    def post(self, request):

        refresh_token = request.COOKIES.get(settings.AUTH_COOKIE_REFRESH)

        if not refresh_token:
            return Response({'detail': 'Refresh token missing'}, status=status.HTTP_401_UNAUTHORIZED)
        
        try:
            refresh  = RefreshToken(refresh_token)
            access   = str(refresh.access_token)

        except Exception:
            return Response({'detail': 'Invalid or expired refresh token'}, status=status.HTTP_401_UNAUTHORIZED)
        
        response = Response({'detail': 'Token refreshed'}, status=status.HTTP_200_OK)

        response.set_cookie(
            settings.AUTH_COOKIE_ACCESS,
            access,
            max_age  = 300,
            httponly = settings.AUTH_COOKIE_HTTP_ONLY,
            secure   = settings.AUTH_COOKIE_SECURE,
            samesite = settings.AUTH_COOKIE_SAMESITE,
            path     = settings.AUTH_COOKIE_PATH,
        )
        
        return response

class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.save()

        refresh = RefreshToken.for_user(user)
        response = Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)

        set_auth_cookies(response, refresh)
        return response


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data['user']

        refresh = RefreshToken.for_user(user)
        response = Response(UserSerializer(user).data, status=status.HTTP_200_OK)

        set_auth_cookies(response, refresh)
        return response


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        response = Response({'detail': 'Logged out'}, status=status.HTTP_200_OK)

        response.delete_cookie(settings.AUTH_COOKIE_ACCESS,  path=settings.AUTH_COOKIE_PATH)
        response.delete_cookie(settings.AUTH_COOKIE_REFRESH, path=settings.AUTH_COOKIE_PATH)

        return response


class MeView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        return Response(UserSerializer(request.user).data)