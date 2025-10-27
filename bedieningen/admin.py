from django.contrib import admin
from .models import Taak
from .models import Bediening, BedieningDeelnemer

admin.site.register(Taak)

class DeelnemerInline(admin.TabularInline):
    model = BedieningDeelnemer
    extra = 0

@admin.register(Bediening)
class BedieningAdmin(admin.ModelAdmin):
    list_display = ("datum", "tijd", "event_naam", "locatie")
    inlines = [DeelnemerInline]

