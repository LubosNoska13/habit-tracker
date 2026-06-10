from allauth.core.exceptions import ImmediateHttpResponse
from allauth.socialaccount.models import SocialAccount, SocialLogin
from django.contrib.auth.models import User
from django.test import RequestFactory, TestCase, override_settings
from rest_framework.test import APITestCase

from app.habits.adapters import RestrictedSocialAdapter

ALLOWED = "owner@example.com"


def make_sociallogin(email):
    user = User(email=email)
    account = SocialAccount(provider="google", extra_data={"email": email})
    return SocialLogin(user=user, account=account)


@override_settings(ALLOWED_EMAIL=ALLOWED)
class AdapterTests(TestCase):
    def setUp(self):
        self.adapter = RestrictedSocialAdapter()
        self.request = RequestFactory().get("/accounts/google/login/callback/")

    def test_allowed_email_passes(self):
        self.adapter.pre_social_login(self.request, make_sociallogin(ALLOWED))

    def test_allowed_email_case_insensitive(self):
        self.adapter.pre_social_login(
            self.request, make_sociallogin("Owner@Example.COM")
        )

    def test_other_email_redirected_to_access_denied(self):
        with self.assertRaises(ImmediateHttpResponse) as ctx:
            self.adapter.pre_social_login(
                self.request, make_sociallogin("intruder@example.com")
            )
        self.assertEqual(ctx.exception.response.url, "/access-denied")

    def test_signup_open_only_for_allowed(self):
        self.assertTrue(
            self.adapter.is_open_for_signup(self.request, make_sociallogin(ALLOWED))
        )
        self.assertFalse(
            self.adapter.is_open_for_signup(
                self.request, make_sociallogin("intruder@example.com")
            )
        )


class AuthEndpointTests(APITestCase):
    def test_user_endpoint_requires_auth(self):
        self.assertEqual(self.client.get("/api/auth/user/").status_code, 403)

    def test_user_endpoint_returns_user(self):
        user = User.objects.create_user(
            "owner", "owner@example.com", "pw", first_name="Ľuboš"
        )
        self.client.force_authenticate(user)
        res = self.client.get("/api/auth/user/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(
            res.json(), {"email": "owner@example.com", "name": "Ľuboš"}
        )

    def test_logout(self):
        user = User.objects.create_user("owner", "owner@example.com", "pw")
        self.client.force_login(user)
        res = self.client.post("/api/auth/logout/")
        self.assertEqual(res.status_code, 204)
        self.assertEqual(self.client.get("/api/auth/user/").status_code, 403)
