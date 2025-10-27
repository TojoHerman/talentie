from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType

def safe_get_ct(model):
    try:
        return ContentType.objects.get_for_model(model)
    except Exception:
        return None

def add_perms(group: Group, perms):
    for p in perms:
        if p is not None:
            group.permissions.add(p)

class Command(BaseCommand):
    help = "Create/update default groups and attach module permissions (view/edit) for Gadoe Talentie CMS."

    def handle(self, *args, **options):
        created_groups = []
        touched_groups = []

        # --- Import models (skip gracefully if an app isn't installed yet) ---
        Lid = Bediening = Aanwezigheid = Trainingsdag = Transactie = Contributie = Brief = Factuur = None
        try:
            from leden.models import Lid           # view_lid / change_lid
        except Exception:
            pass
        try:
            from bedieningen.models import Bediening  # view_bediening / change_bediening
        except Exception:
            pass
        try:
            from presentie.models import Aanwezigheid, Trainingsdag  # view_aanwezigheid / change_aanwezigheid
        except Exception:
            pass
        try:
            from financien.models import Transactie   # view_transactie / change_transactie
        except Exception:
            pass
        try:
            from contributie.models import Contributie  # view_contributie / change_contributie
        except Exception:
            pass
        try:
            from documenten.models import Brief       # view_brief / change_brief
        except Exception:
            pass
        try:
            from facturen.models import Factuur       # view_factuur / change_factuur
        except Exception:
            pass

        # --- Build content types + permissions safely ---
        def perms_for(model, codes=("view", "add", "change", "delete")):
            if model is None:
                return {}
            ct = safe_get_ct(model)
            out = {}
            if ct:
                for c in codes:
                    try:
                        out[c] = Permission.objects.get(content_type=ct, codename=f"{c}_{ct.model}")
                    except Permission.DoesNotExist:
                        out[c] = None
            return out

        p_leden       = perms_for(Lid)
        p_bed         = perms_for(Bediening)
        p_pres        = perms_for(Aanwezigheid)
        p_fin         = perms_for(Transactie)
        p_contrib     = perms_for(Contributie)
        p_brief       = perms_for(Brief)
        p_factuur     = perms_for(Factuur)

        # Presentie also has Trainingsdag, but viewing/editing Aanwezigheid usually implies that.
        # If you want explicit perms on Trainingsdag rows too, uncomment:
        # p_train = perms_for(Trainingsdag)

        # --- Define groups and which perms they get ---
        ROLE_SPEC = {
            # Module: Leden
            "Leden Viewers":   [p_leden.get("view")],
            "Leden Editors":   [p_leden.get("view"), p_leden.get("add"), p_leden.get("change")],
            # Module: Bedieningen
            "Bedieningen Viewers": [p_bed.get("view")],
            "Bedieningen Editors": [p_bed.get("view"), p_bed.get("add"), p_bed.get("change")],
            # Module: Presentie (Aanwezigheid)
            "Presentie Viewers": [p_pres.get("view")],
            "Presentie Editors": [p_pres.get("view"), p_pres.get("add"), p_pres.get("change")],
            # Module: Financiën (Transactie)
            "Financien Viewers": [p_fin.get("view")],
            "Financien Editors": [p_fin.get("view"), p_fin.get("add"), p_fin.get("change")],
            # Module: Contributie
            "Contributie Viewers": [p_contrib.get("view")],
            "Contributie Editors": [p_contrib.get("view"), p_contrib.get("add"), p_contrib.get("change")],
            # Module: Documenten (Brieven)
            "Documenten Viewers": [p_brief.get("view")],
            "Documenten Editors": [p_brief.get("view"), p_brief.get("add"), p_brief.get("change")],
            # Module: Facturen/Offertes
            "Facturen Viewers": [p_factuur.get("view")],
            "Facturen Editors": [p_factuur.get("view"), p_factuur.get("add"), p_factuur.get("change")],
        }

        # --- Create/update groups ---
        for gname, perms in ROLE_SPEC.items():
            group, was_created = Group.objects.get_or_create(name=gname)
            if was_created:
                created_groups.append(gname)
            touched_groups.append(gname)
            # Ensure view perms are always included if any edit perms are given (defensive)
            add_perms(group, perms)

        # --- Report ---
        if created_groups:
            self.stdout.write(self.style.SUCCESS(f"Created groups: {', '.join(created_groups)}"))
        self.stdout.write(self.style.SUCCESS(f"Updated groups: {', '.join(touched_groups)}"))
        self.stdout.write(self.style.SUCCESS("Done. Assign users to groups via Django Admin → Users → Groups."))
