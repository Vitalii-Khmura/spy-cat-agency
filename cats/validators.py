from rest_framework import serializers

from common.services.breed_validation import is_valid_breed


def validate_breed_value(value: str) -> str:
    if not is_valid_breed(value):
        raise serializers.ValidationError(f"Breed '{value}' is unknown.")
    return value


