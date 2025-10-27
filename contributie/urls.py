from django.urls import path
from django.contrib.auth.decorators import login_required, permission_required
from django.views.generic import TemplateView
from .views import contributie_lijst

app_name= "contributie"

presentie_view = login_required(
    permission_required("contributie.view_betaling", raise_exception=True)(
        TemplateView.as_view(template_name="contributie/index.html")
    )
)

urlpatterns = [
    path("", contributie_lijst, name="contributie_lijst"),
]