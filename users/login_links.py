"""Signing in with a link from an email, no password needed.

A link works once: it carries a fingerprint of the account (last sign-in time, email and
password), and signing in changes the last sign-in time. A link asked for on the login
page lives LOGIN_MAX_AGE; the link in the "your cabinet is ready" and "payment received"
emails lives longer, WELCOME_MAX_AGE, since people open those later.
"""

import hashlib

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core import signing
from django.core.cache import cache
from django.urls import reverse
from django.utils import translation
from django.utils.http import url_has_allowed_host_and_scheme

from enf import mail

SALT = 'users.login-link'
LOGIN_MAX_AGE = 60 * 15            # 15 minutes
WELCOME_MAX_AGE = 60 * 60 * 24 * 7  # 7 days
SEND_INTERVAL = 60                  # seconds between link emails for one account


def _fingerprint(user):
    raw = f'{user.pk}|{user.last_login}|{user.email}|{user.password}'
    return hashlib.sha256(raw.encode()).hexdigest()[:20]


def link(request, user, next_url='', long=False):
    """The sign-in link, in the user's language. Without a request (a payment webhook)
    the address is built from SITE_URL."""
    token = signing.dumps({'u': user.pk, 'f': _fingerprint(user), 'n': next_url, 'l': int(long)}, salt=SALT)
    with translation.override(user.language or settings.LANGUAGE_CODE):
        path = reverse('users:link_login', args=[token])
    return request.build_absolute_uri(path) if request is not None else settings.SITE_URL + path


def user_from(token):
    """(user, next_url) for a valid unused link, else None."""
    try:
        data = signing.loads(token, salt=SALT, max_age=WELCOME_MAX_AGE)
        user = get_user_model().objects.get(pk=data['u'])
    except (signing.BadSignature, KeyError, TypeError, ValueError, get_user_model().DoesNotExist):
        return None
    if data.get('f') != _fingerprint(user):
        return None
    if not data.get('l'):
        try:
            signing.loads(token, salt=SALT, max_age=LOGIN_MAX_AGE)
        except signing.SignatureExpired:
            return None
    next_url = data.get('n') or ''
    if not url_has_allowed_host_and_scheme(next_url, allowed_hosts=None):
        next_url = ''
    return user, next_url


def may_send(user):
    return cache.add(f'login-link:{user.pk}', 1, SEND_INTERVAL)


def send(request, user, next_url=''):
    mail.send('users/email/login_link', [user.email], user.language,
              {'user': user, 'link': link(request, user, next_url)})
