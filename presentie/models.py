from django.db import models
from django.core.validators import RegexValidator
from django.utils import formats

CODE_CHOICES = (
    ("", "—"),
    ("X", "Aanwezig"),
    ("Z", "Ziekte"),
    ("OA", "Onwettig Afwezig"),
    ("AG", "Afwezig Gemeld"),
)

class Trainingsdag(models.Model):
    datum = models.DateField(unique=True)  # only Sundays will be created
    class Meta:
        ordering = ["-datum"]
    def __str__(self):
        return formats.date_format(self.datum, "DATE_FORMAT")

class Aanwezigheid(models.Model):
    trainingsdag = models.ForeignKey(Trainingsdag, on_delete=models.CASCADE, related_name="aanwezigheden")
    lid = models.ForeignKey("leden.Lid", on_delete=models.CASCADE, related_name="aanwezigheden")
    code = models.CharField(
        max_length=2,
        blank=True,
        choices=CODE_CHOICES,
        validators=[RegexValidator(regex=r"^(|X|Z|OA|AG)$", message="Ongeldige code.")]
    )

    class Meta:
        unique_together = ("trainingsdag", "lid")
        indexes = [
            models.Index(fields=["trainingsdag", "lid"]),
        ]
