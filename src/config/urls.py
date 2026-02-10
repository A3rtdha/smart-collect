from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from payouts.views import PayoutRequestViewSet

router = DefaultRouter()
router.register("payouts", PayoutRequestViewSet, basename="payout")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include(router.urls)),
]

