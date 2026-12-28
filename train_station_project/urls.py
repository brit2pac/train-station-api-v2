from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
)

from user.views import TokenObtainView, TokenRefreshTaggedView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/station/", include("station.urls")),
    path("api/user/", include("user.urls")),
    path(
        "api/user/token/",
        TokenObtainView.as_view(),
        name="token_obtain",
    ),
    path(
        "api/user/token/refresh/",
        TokenRefreshTaggedView.as_view(),
        name="token_refresh",
    ),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="docs",
    ),
]
