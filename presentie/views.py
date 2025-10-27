from datetime import date, timedelta
from calendar import monthrange
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.db import transaction
from django.shortcuts import render
from django.utils import timezone

from .models import Trainingsdag, Aanwezigheid, CODE_CHOICES
from leden.models import Lid

def _first_last_day_of_month(year: int, month: int):
    last = monthrange(year, month)[1]
    return date(year, month, 1), date(year, month, last)

def _sundays_in_range(d1: date, d2: date):
    # find first sunday on/after d1 (Python: Monday=0 ... Sunday=6)
    offset = (6 - d1.weekday()) % 7
    cur = d1 + timedelta(days=offset)
    while cur <= d2:
        yield cur
        cur += timedelta(days=7)

@login_required
@permission_required("presentie.view_aanwezigheid", raise_exception=True)
def presentie_lijst(request):
    # month/year filters (default = current month)
    today = timezone.localdate()
    try:
        year = int(request.GET.get("jaar", today.year))
        month = int(request.GET.get("maand", today.month))
    except ValueError:
        year, month = today.year, today.month

    start, end = _first_last_day_of_month(year, month)

    # Ensure Trainingsdag rows exist for all Sundays in the month
    created = 0
    with transaction.atomic():
        for d in _sundays_in_range(start, end):
            obj, was_created = Trainingsdag.objects.get_or_create(datum=d)
            if was_created:
                created += 1
    if created:
        messages.info(request, f"{created} trainingsdagen toegevoegd voor {month:02d}-{year}.")

    # Fetch Sundays (columns)
    sundays = list(Trainingsdag.objects.filter(datum__range=(start, end)).order_by("datum"))

    # Fetch leden (rows) — adjust ordering to your Lid model fields
    leden = list(Lid.objects.all().order_by("achternaam", "voornaam"))

    # Build a matrix: (lid_id, dag_id) -> Aanwezigheid
    aanwezigheden = Aanwezigheid.objects.filter(trainingsdag__in=sundays, lid__in=leden)
    cell = {(a.lid_id, a.trainingsdag_id): a for a in aanwezigheden}

    # Handle POST save
    if request.method == "POST" and request.user.has_perm("presentie.change_aanwezigheid"):
        with transaction.atomic():
            for l in leden:
                for d in sundays:
                    field_name = f"att_{l.id}_{d.id}"
                    code = (request.POST.get(field_name) or "").strip().upper()
                    # normalize allowed aliases
                    if code in {"O.A.", "OA"}: code = "OA"
                    if code in {"A.G.", "AG"}: code = "AG"
                    if code not in {"", "X", "Z", "OA", "AG"}:
                        continue  # skip invalid silently; or collect errors if you prefer

                    obj = cell.get((l.id, d.id))
                    if obj:
                        if obj.code != code:
                            obj.code = code
                            obj.save(update_fields=["code"])
                    else:
                        if code != "":
                            obj = Aanwezigheid.objects.create(trainingsdag=d, lid=l, code=code)
                            cell[(l.id, d.id)] = obj

        messages.success(request, "Aanwezigheid opgeslagen.")

    # For initial form values
    codes_map = {k: v for k, v in CODE_CHOICES}

    ctx = {
        "leden": leden,
        "sundays": sundays,
        "cell": cell,          # for quick lookup in template
        "year": year,
        "month": month,
        "codes": codes_map,    # choices map (not strictly needed)
    }
    return render(request, "presentie/lijst.html", ctx)
