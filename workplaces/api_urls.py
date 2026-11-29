from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .api_views import WorkplaceMoveAPIView, WorkplaceViewSet

router = DefaultRouter()
router.register(
    "",
    WorkplaceViewSet,
    basename="workplace",
)

urlpatterns = [
    path("move/", WorkplaceMoveAPIView.as_view(), name="workplace-move"),
    path("", include(router.urls)),
]
