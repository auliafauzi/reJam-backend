import os
from .base import *

DEBUG = False

ALLOWED_HOSTS = ["api.rejam.click", "127.0.0.1", "localhost"]

# Security Settings
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# CSRF Fixes
USE_X_FORWARDED_HOST = True
CSRF_TRUSTED_ORIGINS = ["https://api.rejam.click"]
