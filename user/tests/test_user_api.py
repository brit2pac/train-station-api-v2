from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

REGISTER_URL = reverse("user:create")
TOKEN_URL = reverse("token_obtain")
ME_URL = reverse("user:manage")


class UserApiTests(APITestCase):
    def test_register_hashes_password(self):
        payload = {
            "username": "new",
            "email": "n@test.com",
            "password": "pass12345",
        }
        res = self.client.post(REGISTER_URL, payload)
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertNotIn("password", res.data)
        user = get_user_model().objects.get(username="new")
        self.assertTrue(user.check_password("pass12345"))

    def test_register_rejects_duplicate_email_case_insensitively(self):
        get_user_model().objects.create_user(
            "existing", "same@test.com", "pass12345"
        )
        response = self.client.post(
            REGISTER_URL,
            {
                "username": "another",
                "email": "SAME@test.com",
                "password": "pass12345",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("email", response.data)

    def test_cannot_register_as_staff(self):
        payload = {
            "username": "x",
            "email": "x@test.com",
            "password": "pass12345",
            "is_staff": True,
        }
        self.client.post(REGISTER_URL, payload)
        self.assertFalse(get_user_model().objects.get(username="x").is_staff)

    def test_token_obtain(self):
        get_user_model().objects.create_user("u", "u@test.com", "pass12345")
        res = self.client.post(
            TOKEN_URL, {"username": "u", "password": "pass12345"}
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("access", res.data)

    def test_me_requires_auth(self):
        res = self.client.get(ME_URL)
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_me_returns_profile(self):
        user = get_user_model().objects.create_user(
            "u", "u@test.com", "pass12345"
        )
        self.client.force_authenticate(user)
        res = self.client.get(ME_URL)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["username"], "u")

    def test_register_rejects_weak_and_common_passwords(self):
        weak_passwords = ["12345", "qwert", "12345678", "password"]
        for password in weak_passwords:
            with self.subTest(password=password):
                payload = {
                    "username": f"user_{password}",
                    "email": "weak@test.com",
                    "password": password,
                }
                res = self.client.post(REGISTER_URL, payload)
                self.assertEqual(
                    res.status_code, status.HTTP_400_BAD_REQUEST
                )
                self.assertIn("password", res.data)
        self.assertEqual(get_user_model().objects.count(), 0)
