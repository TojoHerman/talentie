from decimal import Decimal, InvalidOperation
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, HttpResponseBadRequest
from django.template.loader import render_to_string
from django.utils import timezone
from .models import Factuur, FactuurRegel

@login_required
def factuur_lijst(request):
    qs = Factuur.objects.order_by("-aangemaakt_op")[:100]
    return render(request, "facturen/lijst.html", {"items": qs})

@login_required
def factuur_editor(request, pk=None):
    f = get_object_or_404(Factuur, pk=pk) if pk else None
    ctx = {
        "f": f,
        "init": {
            "type": (f.type if f else "OFFERTE"),
            "nummer": (f.nummer if f else ""),
            "datum": (f.datum.isoformat() if f else timezone.localdate().isoformat()),
            "aan_naam": (f.aan_naam if f else ""),
            "onderwerp": (f.onderwerp if f else ""),
            "opmerking": (f.opmerking if f else "Ps: dit bedrag omhelst crewmember fee, transport en onvoorzien"),
            "ondertekenaar_naam": (f.ondertekenaar_naam if f else "Beukenhout A."),
            "ondertekenaar_rol":  (f.ondertekenaar_rol  if f else "Penningmeester"),
        },
        "regels": (list(f.regels.all()) if f else []),
    }
    return render(request, "facturen/editor.html", ctx)

@login_required
def factuur_opslaan(request):
    if request.method != "POST":
        return HttpResponseBadRequest("POST required")

    pk = request.POST.get("pk")
    if pk:
        f = get_object_or_404(Factuur, pk=pk)
    else:
        f = Factuur(auteur=request.user)

    from datetime import date
    f.type      = request.POST.get("type") or "OFFERTE"
    f.nummer    = request.POST.get("nummer") or ""
    f.datum     = date.fromisoformat(request.POST.get("datum"))
    f.aan_naam  = request.POST.get("aan_naam") or ""
    f.onderwerp = request.POST.get("onderwerp") or ""
    f.opmerking = request.POST.get("opmerking") or ""
    f.ondertekenaar_naam = request.POST.get("ondertekenaar_naam") or ""
    f.ondertekenaar_rol  = request.POST.get("ondertekenaar_rol") or ""
    f.save()

    # regels: keys like r_desc_0, r_amt_0, r_desc_1, r_amt_1 ...
    FactuurRegel.objects.filter(factuur=f).delete()
    index = 0
    created = 0
    while True:
        desc = request.POST.get(f"r_desc_{index}")
        amt  = request.POST.get(f"r_amt_{index}")
        if desc is None and amt is None:
            break
        if (desc or "").strip() or (amt or "").strip():
            try:
                bedrag = Decimal((amt or "0").replace(",", "."))
            except InvalidOperation:
                bedrag = Decimal("0")
            FactuurRegel.objects.create(factuur=f, omschrijving=(desc or "").strip(), bedrag_srd=bedrag, volgorde=index)
            created += 1
        index += 1

    messages.success(request, "Opgeslagen.")
    return redirect("facturen:factuur_bewerk", pk=f.pk)

@login_required
def factuur_pdf(request, pk):
    from weasyprint import HTML, CSS
    f = get_object_or_404(Factuur, pk=pk)
    regels = list(f.regels.all())
    # compute total in Python
    totaal = sum((r.bedrag_srd or 0) for r in regels)

    html = render_to_string(
        "facturen/pdf.html",
        {"f": f, "regels": regels, "totaal": totaal, "request": request},
    )
    pdf = HTML(string=html, base_url=request.build_absolute_uri("/")).write_pdf(
        stylesheets=[CSS(string="@page { size: A4; margin: 16mm }")]
    )
    resp = HttpResponse(pdf, content_type="application/pdf")
    resp["Content-Disposition"] = f'attachment; filename="{f.type.lower()}-{f.pk}.pdf"'
    return resp