from django.urls import path
from .views import bediening_lijst, bediening_nieuw, bediening_bewerk, bediening_kaart
from django.contrib.auth.decorators import login_required, permission_required
from django.views.generic import TemplateView

app_name = "bedieningen"

presentie_view = login_required(
    permission_required("bedieningen.view_taak", raise_exception=True)(
        TemplateView.as_view(template_name="bedieningen/index.html")
    )
)

urlpatterns = [
    # path("", presentie_view, name="bedieningen_index"),
    path("", bediening_lijst, name="bediening_lijst"),
    path("nieuw/", bediening_nieuw, name="bediening_nieuw"),
    path("<int:pk>/bewerken/", bediening_bewerk, name="bediening_bewerk"),
    path("<int:pk>/kaart/", bediening_kaart, name="bediening_kaart"),
]