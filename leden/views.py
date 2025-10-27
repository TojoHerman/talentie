from django.contrib.auth.decorators import login_required, permission_required
from django.core.paginator import Paginator
from django.db.models import Count
from django.shortcuts import redirect, render, get_object_or_404
from django.contrib import messages
from django.db import models
from io import BytesIO
from datetime import datetime
from django.http import HttpResponse

from .models import Lid
from .forms import LidForm  # if you created AanmeldForm, import that instead

@login_required
@permission_required("leden.view_lid", raise_exception=True)
def leden_lijst(request):
    q = (request.GET.get("q") or "").strip()
    qs = Lid.objects.all().order_by("achternaam", "voornaam")
    if q:
        qs = qs.filter(
            models.Q(voornaam__icontains=q) |
            models.Q(achternaam__icontains=q) |
            models.Q(functie__icontains=q)
        )
    totaal = qs.count()
    actief = qs.filter(actief=True).count()
    per_functie = qs.values("functie").annotate(aantal=Count("id")).order_by("functie")

    paginator = Paginator(qs, 12)
    page = request.GET.get("page")
    leden = paginator.get_page(page)

    return render(request, "leden/lijst.html", {
        "leden": leden, "q": q, "totaal": totaal, "actief": actief, "per_functie": per_functie
    })


@login_required
@permission_required("leden.add_lid", raise_exception=True)
def leden_nieuw(request):
    if request.method == "POST":
        form = LidForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Lid is opgeslagen.")
            return redirect("leden:leden_lijst")   # <-- namespaced
    else:
        form = LidForm()
    return render(request, "leden/form.html", {"form": form, "mode": "nieuw"})


@login_required
@permission_required("leden.change_lid", raise_exception=True)
def leden_bewerk(request, lid_id):
    lid = get_object_or_404(Lid, pk=lid_id)
    if request.method == "POST":
        form = LidForm(request.POST, request.FILES, instance=lid)
        if form.is_valid():
            form.save()
            messages.success(request, "Lid is bijgewerkt.")
            return redirect("leden:leden_lijst")   # <-- namespaced
    else:
        form = LidForm(instance=lid)
    return render(request, "leden/form.html", {"form": form, "mode": "bewerken", "lid": lid})


def leden_aanmelden(request):  # public
    if request.method == "POST":
        form = LidForm(request.POST, request.FILES)
        if "email" in form.fields:
            form.fields["email"].required = False
        if form.is_valid():
            lid = form.save()
            messages.success(request, f"Bedankt voor je aanmelding, {lid}!")
            return redirect("leden:leden_aanmelden_bedankt")  # namespaced
        else:
            # Log to console on PA; also rendered by the errors block above
            print("AanmeldForm errors:", form.errors)
    else:
        form = LidForm()
        if "email" in form.fields:
            form.fields["email"].required = False
    return render(request, "leden/aanmelden.html", {"form": form})


def leden_aanmelden_bedankt(request):
    return render(request, "leden/aanmelden_bedankt.html")

@login_required
@permission_required("leden.view_lid", raise_exception=True)
def leden_export_xlsx(request):
    """
    Export Leden to Excel. Falls back to CSV if openpyxl is not installed.
    Respects the same ?q= search as the list page.
    """
    q = (request.GET.get("q") or "").strip()
    qs = Lid.objects.all().order_by("achternaam", "voornaam")
    if q:
        qs = qs.filter(
            models.Q(voornaam__icontains=q) |
            models.Q(achternaam__icontains=q) |
            models.Q(email__icontains=q)
        )

    # Columns you want in the spreadsheet (safe getattr to avoid errors)
    headers = [
        "Voornaam", "Achternaam", "E-mail",
        "Geboorte datum", "Lid vanaf",
        "Gemeente", "Leiding gevende",
        "Beroep / Studie",
        "Reden tot inschrijving", "Wat wilt u doen in de groep?",
        "Eerder lid v/e groep (welke?)", "Wat deed u in de groep?",
        "Bediening in de gemeente", "Dienstdagen en tijden",
        "Burgerlijke staat",
        "Paramaribo d.d.", "Handtekening (naam)"
    ]

    rows = []
    for l in qs:
        # helper for dates
        fmt = lambda d: d.strftime("%Y-%m-%d") if d else ""
        # handle choices label if defined
        get_burgerlijk = getattr(l, "get_burgerlijke_staat_display", None)
        burgerlijk = get_burgerlijk() if callable(get_burgerlijk) else getattr(l, "burgerlijke_staat", "")

        rows.append([
            getattr(l, "voornaam", ""),
            getattr(l, "achternaam", ""),
            getattr(l, "email", ""),
            fmt(getattr(l, "geboortedatum", None)),
            fmt(getattr(l, "startdatum", None)),  # “Lid vanaf”
            getattr(l, "gemeente", ""),
            getattr(l, "leiding_gevende", ""),
            getattr(l, "beroep_studie", ""),
            getattr(l, "reden_tot_inschrijving", ""),
            getattr(l, "wens_in_groep", ""),
            getattr(l, "eerder_lid_van", ""),
            getattr(l, "deed_in_groep", ""),
            getattr(l, "bediening_in_gemeente", ""),
            getattr(l, "dienstdagen_tijden", ""),
            burgerlijk,
            fmt(getattr(l, "paramaribo_datum", None)),
            getattr(l, "handtekening_naam", ""),
        ])

    # Try Excel first
    try:
        from openpyxl import Workbook
        from openpyxl.utils import get_column_letter

        wb = Workbook()
        ws = wb.active
        ws.title = "Leden"

        # header
        ws.append(headers)
        # body
        for r in rows:
            ws.append(r)

        # basic width tweak
        for col_idx, header in enumerate(headers, start=1):
            ws.column_dimensions[get_column_letter(col_idx)].width = max(14, len(header) + 2)

        buff = BytesIO()
        wb.save(buff)
        buff.seek(0)

        filename = f"leden_export_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"
        resp = HttpResponse(
            buff.getvalue(),
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        resp["Content-Disposition"] = f'attachment; filename="{filename}"'
        return resp

    except Exception:
        # Fallback to CSV so the user still gets a file even if openpyxl is missing
        import csv
        from io import StringIO
        si = StringIO()
        cw = csv.writer(si)
        cw.writerow(headers)
        cw.writerows(rows)
        data = si.getvalue().encode("utf-8-sig")  # Excel-friendly BOM
        filename = f"leden_export_{datetime.now().strftime('%Y%m%d_%H%M')}.csv"
        resp = HttpResponse(data, content_type="text/csv; charset=utf-8")
        resp["Content-Disposition"] = f'attachment; filename="{filename}"'
        return resp
