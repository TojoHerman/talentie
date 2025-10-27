from django.apps import AppConfig


class ContributieConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = "contributie"            # backend blijft hetzelfde
    verbose_name = "Contributie"    # wat je in de admin ziet