from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CatViewSet

router = DefaultRouter()
router.register(r"cats", CatViewSet, basename="cat")

urlpatterns = [
    path("", include(router.urls)),
]


