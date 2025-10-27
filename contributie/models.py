from django.db import models

class Contributie(models.Model):
    lid = models.ForeignKey("leden.Lid", on_delete=models.CASCADE, related_name="contributies")
    jaar = models.IntegerField()
    maand = models.IntegerField()  # 1..12
    bedrag = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)  # SRD amount

    class Meta:
        unique_together = ("lid", "jaar", "maand")
        indexes = [models.Index(fields=["jaar", "maand", "lid"])]

    def __str__(self):
        return f"{self.lid} - {self.jaar}-{self.maand:02d} SRD {self.bedrag or 0}"
