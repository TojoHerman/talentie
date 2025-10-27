from django.urls import path
from django.contrib.auth.decorators import login_required, permission_required
from django.views.generic import TemplateView
from .views import presentie_lijst

app_name = "presentie"

presentie_view = login_required(
    permission_required("presentie.view_aanwezigheid", raise_exception=True)(
        TemplateView.as_view(template_name="presentie/index.html")
    )
)

urlpatterns = [
    path("", presentie_lijst, name="presentie_lijst"),
]