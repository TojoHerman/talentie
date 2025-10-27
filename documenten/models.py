from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Brief(models.Model):
    auteur = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="brieven")
    datum = models.DateField(null=True, blank=True)
    aan = models.CharField(max_length=255, blank=True)
    onderwerp = models.CharField(max_length=255, blank=True)
    inhoud_html = models.TextField(blank=True)

    aangemaakt_op = models.DateTimeField(auto_now_add=True)
    bijgewerkt_op = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.onderwerp or f"Brief #{self.pk}"
