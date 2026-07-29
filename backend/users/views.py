from django.conf import settings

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

