from django.db import models
from leden.models import Lid

class Taak(models.Model):
    naam = models.CharField(max_length=120)
    team = models.CharField(max_length=120, blank=True)
    verantwoordelijke = models.ForeignKey(Lid, null=True, blank=True, on_delete=models.SET_NULL)
    notities = models.TextField(blank=True)

    class Meta:
        verbose_name = "Taak"
        verbose_name_plural = "Bedieningen / Taken"

    def __str__(self):
        return self.naam

class Bediening(models.Model):
    """Een optreden/performance event."""
    datum = models.DateField()
    tijd = models.TimeField()
    event_naam = models.CharField(max_length=120)
    locatie = models.CharField(max_length=120, blank=True)
    opmerkingen = models.TextField(blank=True)

    # Geselecteerde leden via through-model zodat we later rol/opmerking/aanwezig kunnen bijhouden
    leden = models.ManyToManyField(Lid, through="BedieningDeelnemer", related_name="optredens", blank=True)

    class Meta:
        ordering = ["-datum", "-tijd"]

    def __str__(self):
        return f"{self.event_naam} – {self.datum} {self.tijd}"


class BedieningDeelnemer(models.Model):
    """Koppelt een lid aan een specifieke bediening (performance)."""
    bediening = models.ForeignKey(Bediening, on_delete=models.CASCADE, related_name="deelnemers")
    lid = models.ForeignKey(Lid, on_delete=models.CASCADE)
    rol = models.CharField(max_length=40, blank=True)        # bv. danser, drummer, zanger
    aanwezig = models.BooleanField(default=False)
    opmerking = models.CharField(max_length=200, blank=True)

    class Meta:
        unique_together = ("bediening", "lid")
        verbose_name = "Deelnemer"
        verbose_name_plural = "Deelnemers"

    def __str__(self):
        return f"{self.lid} @ {self.bediening}"

