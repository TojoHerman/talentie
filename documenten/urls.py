from django.urls import path
from .views import documenten_lijst, brief_editor, brief_pdf, brief_opslaan, brief_pdf_by_id  # brief_pdf is optional (server-side PDF)

app_name = "documenten"

urlpatterns = [
    path("", documenten_lijst, name="documenten_lijst"),
    path("brief/nieuw/", brief_editor, name="brief_editor"),
    path("brief/pdf/", brief_pdf, name="brief_pdf"),      # optional (needs WeasyPrint)
    path("brief/<int:pk>/", brief_editor, name="brief_bewerk"),             # edit screen
    path("brief/opslaan/", brief_opslaan, name="brief_opslaan"),            # POST create/update
    path("brief/<int:pk>/pdf/", brief_pdf_by_id, name="brief_pdf_by_id"),   # download pdf
]
