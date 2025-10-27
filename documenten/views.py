from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, HttpResponseBadRequest
from django.template.loader import render_to_string
from django.utils import timezone
from django.urls import reverse

from .models import Brief

@login_required
def documenten_lijst(request):
    docs = [
        {"naam": "Brievenhoofd", "url": reverse("documenten:brief_editor")},
        {"naam": "Facturen / Offertes", "url": reverse("facturen:factuur_lijst")},
    ]
    # Optional: also list saved letters here as before
    return render(request, "documenten/lijst.html", {"docs": docs})

@login_required
def brief_editor(request, pk=None):
    """Render editor for new or existing letter."""
    b = None
    if pk:
        b = get_object_or_404(Brief, pk=pk)
    ctx = {
        "b": b,
        "init_datum": (b.datum.isoformat() if b and b.datum else timezone.localdate().isoformat()),
        "init_aan": (b.aan if b else ""),
        "init_onderwerp": (b.onderwerp if b else ""),
        "init_inhoud": (b.inhoud_html if b else "<p>Geachte …,</p><p></p><p>Met vriendelijke groet,</p><p><strong>Gadoe Talentie</strong></p>"),
    }
    return render(request, "documenten/brief_editor.html", ctx)

@login_required
def brief_opslaan(request):
    """Create or update a Brief from editor POST; then redirect back to edit screen."""
    if request.method != "POST":
        return HttpResponseBadRequest("POST required")

    pk = request.POST.get("pk")
    datum = request.POST.get("datum") or None
    aan = request.POST.get("aan", "")
    onderwerp = request.POST.get("onderwerp", "")
    inhoud_html = request.POST.get("inhoud_html", "")

    if pk:
        b = get_object_or_404(Brief, pk=pk)
    else:
        b = Brief(auteur=request.user)

    b.aan = aan
    b.onderwerp = onderwerp
    b.inhoud_html = inhoud_html
    try:
        from datetime import date
        b.datum = date.fromisoformat(datum) if datum else None
    except Exception:
        b.datum = None

    b.save()
    messages.success(request, "Brief opgeslagen.")
    return redirect("documenten:brief_bewerk", pk=b.pk)

@login_required
def brief_pdf_by_id(request, pk):
    """Generate a PDF from a saved Brief using WeasyPrint."""
    from weasyprint import HTML, CSS  # you already installed this
    b = get_object_or_404(Brief, pk=pk)
    html = render_to_string("documenten/brief_pdf.html", {
        "datum": (b.datum.isoformat() if b.datum else ""),
        "aan": b.aan,
        "onderwerp": b.onderwerp,
        "inhoud_html": b.inhoud_html,
        "request": request,
    })
    pdf = HTML(string=html, base_url=request.build_absolute_uri("/")).write_pdf(
        stylesheets=[CSS(string="@page { size: A4; margin: 20mm }")]
    )
    resp = HttpResponse(pdf, content_type="application/pdf")
    resp["Content-Disposition"] = f'attachment; filename="brief-{b.pk}.pdf"'
    return resp

@login_required
def brief_pdf(request):
    """
    Expects POST with the same form fields from the editor; renders a clean PDF.
    pip install weasyprint (also lib dependencies if on Linux)
    """
    try:
        from weasyprint import HTML, CSS
    except Exception:
        return HttpResponse("WeasyPrint not installed", status=500)

    html = render_to_string("documenten/brief_pdf.html", {
        "datum": request.POST.get("datum", ""),
        "aan": request.POST.get("aan", ""),
        "onderwerp": request.POST.get("onderwerp", ""),
        "inhoud_html": request.POST.get("inhoud_html", ""),  # WYSIWYG content
    })
    pdf = HTML(string=html, base_url=request.build_absolute_uri("/")).write_pdf(
        stylesheets=[CSS(string="@page { size: A4; margin: 20mm }")]
    )
    resp = HttpResponse(pdf, content_type="application/pdf")
    resp["Content-Disposition"] = 'attachment; filename="brief.pdf"'
    return resp
