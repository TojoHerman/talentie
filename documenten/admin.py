from django.contrib import admin
from .models import Brief

@admin.register(Brief)
class BriefAdmin(admin.ModelAdmin):
    list_display = ("id", "onderwerp", "aan", "datum", "auteur", "aangemaakt_op")
    search_fields = ("onderwerp", "aan", "inhoud_html", "auteur__username")
    list_filter = ("datum", "aangemaakt_op")
