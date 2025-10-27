from decimal import Decimal
from django.db import models
from django.conf import settings

class Categorie(models.Model):
    NAAM_MAX = 60
    naam = models.CharField(max_length=NAAM_MAX, unique=True)
    actief = models.BooleanField(default=True)

    class Meta:
        ordering = ["naam"]

    def __str__(self):
        return self.naam

class Transactie(models.Model):
    INKOMST = "IN"
    UITGAVE = "OUT"
    TYPE_CHOICES = [(INKOMST, "Inkomst"), (UITGAVE, "Uitgave")]

    datum = models.DateField()
    type = models.CharField(max_length=3, choices=TYPE_CHOICES)
    categorie = models.ForeignKey(Categorie, on_delete=models.PROTECT, related_name="transacties")
    bedrag_srd = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    omschrijving = models.CharField(max_length=200, blank=True)

    # referenties
    bediening = models.ForeignKey("bedieningen.Bediening", null=True, blank=True, on_delete=models.SET_NULL, related_name="transacties")
    lid = models.ForeignKey("leden.Lid", null=True, blank=True, on_delete=models.SET_NULL, related_name="transacties")

    # bewijsstuk (optioneel)
    bewijs = models.FileField(upload_to="bewijzen/", blank=True)

    aangemaakt_op = models.DateTimeField(auto_now_add=True)
    aangemaakt_door = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="transacties_aangemaakt")

    class Meta:
        ordering = ["-datum", "-id"]

    def __str__(self):
        return f"{self.get_type_display()} {self.bedrag_srd} SRD op {self.datum}"
