from django.db import transaction
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema

from .models import Mission
from .models import Target
from .serializers import (
    MissionSerializer,
    MissionCreateSerializer,
    AssignCatSerializer,
    TargetUpdateSerializer,
)

class MissionViewSet(viewsets.ModelViewSet):
    queryset = (
        Mission.objects.select_related("cat").prefetch_related("targets").order_by("-id")
    )

    def get_serializer_class(self):
        if self.action == "create":
            return MissionCreateSerializer
        return MissionSerializer

    @extend_schema(request=AssignCatSerializer, responses=MissionSerializer)
    @action(detail=True, methods=["patch"], url_path="assign")
    def assign(self, request, pk=None):
        mission = self.get_object()
        serializer = AssignCatSerializer(data=request.data, context={"mission": mission})
        serializer.is_valid(raise_exception=True)
        cat = serializer.validated_data["cat"]

        mission.cat = cat
        mission.save(update_fields=["cat_id", "updated_at"])
        return Response(MissionSerializer(mission).data)

    @extend_schema(request=TargetUpdateSerializer, responses=MissionSerializer)
    @action(detail=True, methods=["patch"], url_path=r"targets/(?P<target_id>[^/.]+)")
    @transaction.atomic
    def update_target(self, request, pk=None, target_id=None):
        mission = self.get_object()
        try:
            target = mission.targets.get(pk=target_id)
        except Target.DoesNotExist:
            return Response({"detail": "Target not found."}, status=status.HTTP_404_NOT_FOUND)

        payload = TargetUpdateSerializer(data=request.data, context={"mission": mission, "target": target})
        payload.is_valid(raise_exception=True)

        notes = payload.validated_data.get("notes")
        new_complete = payload.validated_data.get("is_complete")

        if notes is not None:
            target.notes = notes

        if new_complete is True and not target.is_complete:
            target.is_complete = True
            target.completed_at = timezone.now()

        target.save()

        # Auto-complete mission if all targets complete
        if not mission.is_complete and not mission.targets.filter(is_complete=False).exists():
            mission.is_complete = True
            mission.save(update_fields=["is_complete", "updated_at"])

        return Response(MissionSerializer(mission).data)

    def destroy(self, request, *args, **kwargs):
        mission = self.get_object()
        if mission.cat_id is not None:
            return Response({"detail": "Cannot delete assigned mission."}, status=status.HTTP_409_CONFLICT)
        return super().destroy(request, *args, **kwargs)
