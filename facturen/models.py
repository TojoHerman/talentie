from django.db import models
from django.contrib.auth import get_user_model
User = get_user_model()

class Factuur(models.Model):
    TYPE_CHOICES = [("FACTUUR", "Factuur"), ("OFFERTE", "Offerte")]
    nummer      = models.CharField(max_length=50, blank=True)  # e.g. 2025-001
    type        = models.CharField(max_length=10, choices=TYPE_CHOICES, default="OFFERTE")
    datum       = models.DateField()
    aan_naam    = models.CharField(max_length=255)             # “Aan: …”
    onderwerp   = models.CharField(max_length=255, blank=True)  # e.g. Workshop d.d. …
    opmerking   = models.TextField(blank=True)                  # footer note (e.g. Ps: …)
    ondertekenaar_naam = models.CharField(max_length=255, blank=True)
    ondertekenaar_rol  = models.CharField(max_length=255, blank=True)

    auteur      = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    aangemaakt_op = models.DateTimeField(auto_now_add=True)
    bijgewerkt_op = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.type} {self.nummer or self.pk} – {self.aan_naam}"

class FactuurRegel(models.Model):
    factuur   = models.ForeignKey(Factuur, related_name="regels", on_delete=models.CASCADE)
    omschrijving = models.CharField(max_length=255)
    bedrag_srd  = models.DecimalField(max_digits=12, decimal_places=2)  # per line amount
    volgorde    = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["volgorde", "id"]
