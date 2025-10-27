from django.urls import path
from django.contrib.auth.decorators import login_required, permission_required
from django.views.generic import TemplateView
from . import views
from .views import leden_lijst, leden_nieuw, leden_bewerk, leden_aanmelden, leden_aanmelden_bedankt

app_name = "leden"

presentie_view = login_required(
    permission_required("leden.view_lid", raise_exception=True)(
        TemplateView.as_view(template_name="leden/index.html")
    )
)

urlpatterns = [

    path("", leden_lijst, name="leden_lijst"),
    path("nieuw/", leden_nieuw, name="leden_nieuw"),
    path("<int:pk>/bewerken/", leden_bewerk, name="leden_bewerk"),
    path("aanmelden/", leden_aanmelden, name="leden_aanmelden"),  # <-- needed
    path("aanmelden/bedankt/", leden_aanmelden_bedankt, name="leden_aanmelden_bedankt"),
    path("export.xlsx", views.leden_export_xlsx, name="leden_export"),

]
