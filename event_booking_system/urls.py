from django.contrib import admin
from django.urls import include, path

from apps.accounts.views import CustomTokenObtainPairView
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/users/", include("apps.accounts.urls")),
    path("api/events/", include("apps.events.urls")),
    path("api/bookings/", include("apps.bookings.urls")),
    path("api/token/", CustomTokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
]
