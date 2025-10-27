from django.urls import path
from .views import factuur_lijst, factuur_editor, factuur_opslaan, factuur_pdf

app_name = "facturen"
urlpatterns = [
    path("",                      factuur_lijst,  name="factuur_lijst"),
    path("nieuw/",               factuur_editor, name="factuur_nieuw"),
    path("<int:pk>/",            factuur_editor, name="factuur_bewerk"),
    path("opslaan/",             factuur_opslaan, name="factuur_opslaan"),
    path("<int:pk>/pdf/",        factuur_pdf,    name="factuur_pdf"),
]
