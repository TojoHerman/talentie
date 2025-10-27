from django.contrib import admin
from django.urls import path, include
from core.views import dashboard
from django.contrib.auth import views as auth_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("login/",  auth_views.LoginView.as_view(template_name="core/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),

    path("", dashboard, name="dashboard"),

    path("leden/", include(("leden.urls", "leden"), namespace="leden")),
    # path("financien/", include("financien.urls")),
    path("financien/", include(("financien.urls","financien"), namespace="financien")),
    path("bedieningen/", include(("bedieningen.urls", "bedieningen"), namespace="bedieningen")),
    path("presentie/", include("presentie.urls")),
    path("contributie/", include("contributie.urls")),
    path("documenten/", include(("documenten.urls", "documenten"), namespace="documenten")),
    path("facturen/", include(("facturen.urls", "facturen"), namespace="facturen")),
]
