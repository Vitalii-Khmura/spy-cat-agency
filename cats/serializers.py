from rest_framework import serializers

from .models import Cat
from .validators import validate_breed_value


class CatListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cat
        fields = [
            "id",
            "name",
            "years_of_experience",
            "breed",
            "salary",
        ]
        read_only_fields = ["id"]

    def validate_breed(self, value: str) -> str:
        return validate_breed_value(value)


class CatDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cat
        fields = [
            "id",
            "name",
            "years_of_experience",
            "breed",
            "salary",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_breed(self, value: str) -> str:
        return validate_breed_value(value)


class CatSalaryUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cat
        fields = [
            "salary",
        ]


