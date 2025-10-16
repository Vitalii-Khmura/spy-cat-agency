import logging

from rest_framework import viewsets, status
from rest_framework.response import Response

from .models import Cat
from .serializers import CatListSerializer, CatDetailSerializer, CatSalaryUpdateSerializer

logger = logging.getLogger(__name__)


class CatViewSet(viewsets.ModelViewSet):
    queryset = Cat.objects.all().order_by("-id")

    def get_serializer_class(self):
        if self.action == "list":
            return CatListSerializer
        if self.action in {"update", "partial_update"}:
            return CatSalaryUpdateSerializer
        return CatDetailSerializer

