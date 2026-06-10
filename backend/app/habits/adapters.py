from allauth.core.exceptions import ImmediateHttpResponse
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from django.conf import settings
from django.http import HttpResponseRedirect


def _allowed(email: str | None) -> bool:
    return bool(email) and email.lower() == settings.ALLOWED_EMAIL.lower()


class RestrictedSocialAdapter(DefaultSocialAccountAdapter):
    """Single-user gate: only ALLOWED_EMAIL may authenticate."""

    def pre_social_login(self, request, sociallogin):
        email = sociallogin.user.email or sociallogin.account.extra_data.get("email")
        if not _allowed(email):
            raise ImmediateHttpResponse(HttpResponseRedirect("/access-denied"))

    def is_open_for_signup(self, request, sociallogin):
        email = sociallogin.user.email or sociallogin.account.extra_data.get("email")
        return _allowed(email)
