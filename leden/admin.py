from django.contrib import admin
from .models import Lid

@admin.register(Lid)
class LidAdmin(admin.ModelAdmin):
    list_display = ('voornaam', 'achternaam', 'email', 'telefoon', 'adres', 'functie', 'geboorte_datum', 'lid_vanaf', 'actief')
    search_fields = ('voornaam', 'achternaam', 'functie')
    list_filter = ('actief',)
