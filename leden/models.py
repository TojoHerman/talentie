from django.db import models
from datetime import date

class Lid(models.Model):
    FUNCTIE_CHOICES = [
        ("danser", "Danser"),
        ("danseres", "Danseres"),
        ("drummer", "Drummer"),
        ("zanger", "Zanger"),
        ("zangeres", "Zangeres"),
    ]

    voornaam = models.CharField(max_length=50)
    achternaam = models.CharField(max_length=50)
    email = models.EmailField(blank=True)
    telefoon = models.CharField(max_length=20, blank=True)
    adres = models.CharField(max_length=255, blank=True)  # new
    geboorte_datum = models.DateField(blank=True, null=True)
    lid_vanaf = models.DateField(blank=True, null=True)                        # renamed
    functie = models.CharField(max_length=20, choices=FUNCTIE_CHOICES, default="danser")
    actief = models.BooleanField(default=True)

    gemeente              = models.CharField(max_length=120, blank=True)
    leiding_gevende       = models.CharField(max_length=120, blank=True)

    reden_tot_inschrijving = models.TextField(blank=True)
    wens_in_groep          = models.TextField(blank=True, help_text="Wat wilt u doen in de groep?")

    eerder_lid_van         = models.CharField(
        max_length=160, blank=True, help_text="Was u eerder lid v/e groep? Zo ja, welke?"
    )
    deed_in_groep          = models.TextField(blank=True, help_text="Wat deed u in de groep?")
    bediening_in_gemeente  = models.TextField(blank=True)
    dienstdagen_tijden     = models.CharField(max_length=160, blank=True)

    beroep_studie          = models.CharField(max_length=160, blank=True)

    BURGERLIJKE_CHOICES = [
        ("GEHUWD", "Gehuwd"),
        ("ONGEHUWD", "Ongehuwd"),
        ("CONCUBINAAT", "Concubinaat"),
    ]
    burgerlijke_staat      = models.CharField(max_length=12, choices=BURGERLIJKE_CHOICES, blank=True)

    # “Paramaribo d.d.” datum + handtekening (als naam in sierlettertype)
    paramaribo_datum       = models.DateField(null=True, blank=True)
    handtekening_naam      = models.CharField(max_length=160, blank=True)

    # (optioneel had je al)
    # email = models.EmailField(blank=True)

    def __str__(self):
        return f"{self.voornaam} {self.achternaam}".strip()