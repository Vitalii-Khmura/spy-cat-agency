from typing import List

from django.db import transaction
from rest_framework import serializers

from .models import Mission, Target
from cats.models import Cat


class TargetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Target
        fields = [
            "id",
            "name",
            "country",
            "notes",
            "is_complete",
            "completed_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "is_complete", "completed_at", "created_at", "updated_at"]




class MissionSerializer(serializers.ModelSerializer):
    targets = TargetSerializer(many=True, read_only=True)

    class Meta:
        model = Mission
        fields = [
            "id",
            "cat",
            "is_complete",
            "targets",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class MissionCreateSerializer(serializers.ModelSerializer):
    targets = TargetSerializer(many=True)

    class Meta:
        model = Mission
        fields = [
            "targets",
        ]

    def validate_targets(self, value: List[dict]):
        if not isinstance(value, list) or len(value) == 0:
            raise serializers.ValidationError("Provide between 1 and 3 targets.")
        if len(value) > 3:
            raise serializers.ValidationError("Provide between 1 and 3 targets.")
        names = [((t.get("name") or "").strip().lower()) for t in value]
        if len(set(names)) != len(names):
            raise serializers.ValidationError("Target names must be unique within a mission.")
        return value

    @transaction.atomic
    def create(self, validated_data: dict) -> Mission:
        targets_data = validated_data.pop("targets", [])
        # Create mission with defaults: cat=None, is_complete=False
        mission = Mission.objects.create()
        Target.objects.bulk_create(
            [
                Target(
                    mission=mission,
                    name=t["name"].strip(),
                    country=t["country"].strip(),
                    notes=t.get("notes", ""),
                )
                for t in targets_data
            ]
        )
        # If all targets created as complete, mark mission complete
        if not mission.targets.filter(is_complete=False).exists():
            mission.is_complete = True
            mission.save(update_fields=["is_complete", "updated_at"])
        return mission


class AssignCatSerializer(serializers.Serializer):
    cat_id = serializers.PrimaryKeyRelatedField(
        queryset=Cat.objects.all(), source="cat", write_only=True
    )

    def validate(self, attrs):
        mission = self.context.get("mission")
        cat = attrs.get("cat")
        if mission is None or cat is None:
            return attrs
        if mission.is_complete:
            raise serializers.ValidationError({"non_field_errors": ["Cannot assign a completed mission."]})
        if Mission.objects.filter(cat=cat, is_complete=False).exists():
            raise serializers.ValidationError({"cat_id": ["Cat already has an active mission."]})
        return attrs


class TargetUpdateSerializer(serializers.Serializer):
    notes = serializers.CharField(required=False, allow_blank=True)
    is_complete = serializers.BooleanField(required=False)

    def validate(self, attrs):
        mission = self.context.get("mission")
        target = self.context.get("target")
        new_complete = attrs.get("is_complete")
        if new_complete is False:
            raise serializers.ValidationError({"is_complete": "Cannot un-complete a target."})
        notes = attrs.get("notes")
        if notes is not None:
            if (mission and mission.is_complete) or (target and target.is_complete):
                raise serializers.ValidationError({"notes": "Notes cannot be updated on completed mission/target."})
        return attrs


