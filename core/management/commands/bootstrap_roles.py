from django.core.management import BaseCommand
from django.contrib.auth.models import Group, Permission

GROUPS = {
    "FinancienBeheer": ["financien.view_transactie","financien.add_transactie","financien.change_transactie"],
    "LedenBeheer": ["leden.view_lid","leden.add_lid","leden.change_lid"],
    "BedieningenBeheer": ["bedieningen.view_taak","bedieningen.add_taak","bedieningen.change_taak"],
    "PresentieBeheer": ["presentie.view_aanwezigheid","presentie.add_aanwezigheid","presentie.change_aanwezigheid"],
    "ContributieBeheer": ["contributie.view_betaling","contributie.add_betaling","contributie.change_betaling"],
    "OrganisatieAdmin": ["*"],
}

class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        for name, perms in GROUPS.items():
            group, _ = Group.objects.get_or_create(name=name)
            if perms == ["*"]:
                group.permissions.set(Permission.objects.all())
            else:
                codenames = [p.split(".")[1] for p in perms]
                qs = Permission.objects.filter(codename__in=codenames)
                group.permissions.set(qs)
        self.stdout.write(self.style.SUCCESS("Rollen aangemaakt/ bijgewerkt"))
