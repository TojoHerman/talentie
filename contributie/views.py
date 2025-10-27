# contributie/views.py
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.db import transaction
from django.shortcuts import render
from django.utils import timezone

from .models import Contributie
from leden.models import Lid


@login_required
@permission_required("contributie.view_contributie", raise_exception=True)
def contributie_lijst(request):
    # Jaar (default = current year)
    today = timezone.localdate()
    try:
        jaar = int(request.GET.get("jaar", today.year))
    except (TypeError, ValueError):
        jaar = today.year

    # Months as (number, short name)
    maanden = [
        (1, "Jan."), (2, "Feb."), (3, "Mrt."), (4, "Apr."),
        (5, "Mei"),  (6, "Jun."), (7, "Jul."), (8, "Aug."),
        (9, "Sep."), (10, "Okt."), (11, "Nov."), (12, "Dec."),
    ]
    maand_nummers = [n for n, _ in maanden]

    # Rows = leden (auto include new members)
    leden = list(Lid.objects.all().order_by("achternaam", "voornaam"))

    # Existing cells for this year
    qs = Contributie.objects.filter(jaar=jaar, lid__in=leden)
    cell = {(c.lid_id, c.maand): c for c in qs}

    # Save posted amounts
    if request.method == "POST" and request.user.has_perm("contributie.change_contributie"):
        created = updated = 0
        with transaction.atomic():
            for l in leden:
                for m in maand_nummers:
                    field = f"cb_{l.id}_{m}"
                    raw = (request.POST.get(field) or "").strip()

                    amount = None
                    if raw:
                        # Parse to Decimal safely; ignore invalid values
                        try:
                            amount = Decimal(raw.replace(",", "."))
                        except (InvalidOperation, AttributeError):
                            amount = None

                    obj = cell.get((l.id, m))
                    if obj:
                        if obj.bedrag != amount:
                            obj.bedrag = amount
                            obj.save(update_fields=["bedrag"])
                            updated += 1
                    else:
                        if amount is not None:
                            obj = Contributie.objects.create(
                                lid=l, jaar=jaar, maand=m, bedrag=amount
                            )
                            cell[(l.id, m)] = obj
                            created += 1
        messages.success(request, f"Contributie opgeslagen. {created} nieuw, {updated} bijgewerkt.")

    # Totals (per row, per column, grand)
    row_totals = {l.id: Decimal("0.00") for l in leden}
    col_totals = {m: Decimal("0.00") for m in maand_nummers}
    for l in leden:
        s = Decimal("0.00")
        for m in maand_nummers:
            c = cell.get((l.id, m))
            if c and c.bedrag is not None:
                s += c.bedrag
                col_totals[m] += c.bedrag
        row_totals[l.id] = s
    grand_total = sum(col_totals.values(), Decimal("0.00"))

    ctx = {
        "jaar": jaar,
        "maanden": maanden,         # e.g. [(1,"Jan."), ...]
        "leden": leden,
        "cell": cell,               # dict keyed by (lid_id, maand)
        "row_totals": row_totals,   # {lid_id: Decimal}
        "col_totals": col_totals,   # {maand: Decimal}
        "grand_total": grand_total,
    }
    return render(request, "contributie/lijst.html", ctx)
