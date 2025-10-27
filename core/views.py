from django.shortcuts import render
from django.urls import reverse
from django.contrib.auth.decorators import login_required

def _safe_reverse(name):
    try:
        return reverse(name)
    except Exception:
        return None  # hide tile if route is missing

@login_required
def dashboard(request):
    raw = [
        {"naam": "Financiën",  "url": _safe_reverse("financien:transactie_lijst"),  "perm": "financien.view_transactie"},
        {"naam": "Leden",      "url": _safe_reverse("leden:leden_lijst"),          "perm": "leden.view_lid"},
        {"naam": "Bedieningen","url": _safe_reverse("bedieningen:bediening_lijst"),"perm": "bedieningen.view_taak"},
        {"naam": "Presentie",  "url": _safe_reverse("presentie:presentie_lijst"),  "perm": "presentie.view_aanwezigheid"},
        {"naam": "Contributie","url": _safe_reverse("contributie:contributie_lijst"),"perm": "contributie.view_betaling"},
        {"naam": "Documenten", "url": reverse("documenten:documenten_lijst"), "perm": None},
        # Optional: direct “Nieuwe brief”
        # {"naam": "Nieuwe brief", "url": reverse("documenten:brief_editor"), "perm": None},
    ]

    tiles = [t for t in raw if t["url"]]  # keep only tiles whose URL exists

    for t in tiles:
        t["locked"] = not request.user.has_perm(t["perm"])

    return render(request, "core/dashboard.html", {"tegels": tiles})
