from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = ("id", "username", "email", "password", "is_staff")
        read_only_fields = ("is_staff",)
        extra_kwargs = {
            "password": {"write_only": True, "min_length": 8},
            "email": {"required": True},
        }

    @staticmethod
    def _check_password(password, user):
        try:
            validate_password(password, user=user)
        except DjangoValidationError as exc:
            raise serializers.ValidationError(
                {"password": list(exc.messages)}
            )

    def create(self, validated_data):
        email = validated_data.get("email")
        if get_user_model().objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError(
                {"email": "A user with this email already exists."}
            )
        temp_user = get_user_model()(
            username=validated_data.get("username", ""),
            email=validated_data.get("email", ""),
        )
        self._check_password(validated_data["password"], temp_user)
        return get_user_model().objects.create_user(**validated_data)

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        if password:
            self._check_password(password, instance)
        user = super().update(instance, validated_data)
        if password:
            user.set_password(password)
            user.save()
        return user
