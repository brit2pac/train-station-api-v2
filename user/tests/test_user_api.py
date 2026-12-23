from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

REGISTER_URL = reverse("user:create")
TOKEN_URL = reverse("token_obtain")
ME_URL = reverse("user:manage")

STRONG_PASSWORD = "StrongPass!2026"


class UserApiTests(APITestCase):
    def test_register_hashes_password(self):
        payload = {"username": "new", "email": "n@test.com", "password": STRONG_PASSWORD}
        res = self.client.post(REGISTER_URL, payload)
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertNotIn("password", res.data)
        user = get_user_model().objects.get(username="new")
        self.assertTrue(user.check_password(STRONG_PASSWORD))

    def test_cannot_register_as_staff(self):
        payload = {
            "username": "x",
            "email": "x@test.com",
            "password": STRONG_PASSWORD,
            "is_staff": True,
        }
        self.client.post(REGISTER_URL, payload)
        self.assertFalse(get_user_model().objects.get(username="x").is_staff)

    def test_token_obtain(self):
        get_user_model().objects.create_user("u", "u@test.com", STRONG_PASSWORD)
        res = self.client.post(TOKEN_URL, {"username": "u", "password": STRONG_PASSWORD})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("access", res.data)

    def test_me_requires_auth(self):
        res = self.client.get(ME_URL)
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_me_returns_profile(self):
        user = get_user_model().objects.create_user("u", "u@test.com", STRONG_PASSWORD)
        self.client.force_authenticate(user)
        res = self.client.get(ME_URL)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["username"], "u")

    def test_register_rejects_weak_password(self):
        payload = {"username": "weak", "email": "w@test.com", "password": "12345678"}
        res = self.client.post(REGISTER_URL, payload)
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password", res.data)
        self.assertFalse(get_user_model().objects.filter(username="weak").exists())

    def test_me_update_rejects_weak_password(self):
        user = get_user_model().objects.create_user("u", "u@test.com", STRONG_PASSWORD)
        self.client.force_authenticate(user)
        res = self.client.patch(ME_URL, {"password": "12345678"})
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        user.refresh_from_db()
        self.assertTrue(user.check_password(STRONG_PASSWORD))

    def test_me_update_changes_password(self):
        user = get_user_model().objects.create_user("u", "u@test.com", STRONG_PASSWORD)
        self.client.force_authenticate(user)
        res = self.client.patch(ME_URL, {"password": "AnotherPass!2027"})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        user.refresh_from_db()
        self.assertTrue(user.check_password("AnotherPass!2027"))
