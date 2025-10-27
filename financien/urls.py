from django.urls import path
from django.contrib.auth.decorators import login_required, permission_required
from django.views.generic import TemplateView
from .views import transactie_lijst, transactie_nieuw, transactie_bewerk

presentie_view = login_required(
    permission_required("financien.view_transactie", raise_exception=True)(
        TemplateView.as_view(template_name="financien/index.html")
    )
)

app_name = "financien"
urlpatterns = [
    # path("", presentie_view, name="financien_index"),
    path("", transactie_lijst, name="transactie_lijst"),
    path("nieuw/", transactie_nieuw, name="transactie_nieuw"),
    path("<int:pk>/bewerken/", transactie_bewerk, name="transactie_bewerk"),
]