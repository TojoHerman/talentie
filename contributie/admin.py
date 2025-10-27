from django.contrib import admin
from .models import Contributie

@admin.register(Contributie)
class ContributieAdmin(admin.ModelAdmin):
    list_display = ("lid", "jaar", "maand", "bedrag")
    list_filter = ("jaar", "maand")
    search_fields = ("lid__voornaam", "lid__achternaam")