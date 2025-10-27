from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import render, redirect, get_object_or_404
from .models import Bediening, BedieningDeelnemer
from .forms import BedieningForm
from django.db import transaction


def _leden_queryset_from_form(form):
    return form.fields["leden"].queryset if "leden" in form.fields else []


def _selected_ids_for_form(request, form):
    if request.method == "POST":
        values = request.POST.getlist("leden")
        try:
            return [int(v) for v in values]
        except ValueError:
            return []
    if "leden" not in form.fields:
        return []
    initial = form.fields["leden"].initial or []
    return list(initial)


def _split_leden_lists(leden_qs, selected_ids):
    leden_list = list(leden_qs)
    selected_set = set(selected_ids)
    beschikbaar = [lid for lid in leden_list if lid.id not in selected_set]
    geselecteerd = [lid for lid in leden_list if lid.id in selected_set]
    return beschikbaar, geselecteerd


def _sync_deelnemers(bediening, leden):
    """Ensure BedieningDeelnemer rows match the posted leden list."""
    ids = []
    seen = set()
    for lid in leden:
        if lid.id in seen:
            continue
        seen.add(lid.id)
        ids.append(lid.id)
        BedieningDeelnemer.objects.get_or_create(bediening=bediening, lid=lid)

    qs = BedieningDeelnemer.objects.filter(bediening=bediening)
    if ids:
        qs.exclude(lid_id__in=ids).delete()
    else:
        qs.delete()

@login_required
@permission_required("bedieningen.view_bediening", raise_exception=True)
def bediening_lijst(request):
    qs = Bediening.objects.all().order_by("-datum", "-tijd")
    paginator = Paginator(qs, 12)
    page = request.GET.get("page")
    bedieningen = paginator.get_page(page)

    ctx = {
        "bedieningen": bedieningen,
        "totaal": qs.count(),
    }
    return render(request, "bedieningen/lijst.html", ctx)


@login_required
@permission_required("bedieningen.add_bediening", raise_exception=True)
def bediening_nieuw(request):
    if request.method == "POST":
        form = BedieningForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                b = form.save()
                gekozen = form.cleaned_data.get("leden") or []
                _sync_deelnemers(b, gekozen)
            messages.success(request, "Bediening is opgeslagen.")
            return redirect("bedieningen:bediening_bewerk", pk=b.pk)
    else:
        form = BedieningForm()
    leden_qs = _leden_queryset_from_form(form)
    selected_ids = _selected_ids_for_form(request, form)
    beschikbaar, geselecteerd = _split_leden_lists(leden_qs, selected_ids)
    return render(request, "bedieningen/form.html", {
        "form": form,
        "mode": "nieuw",
        "leden_beschikbaar": beschikbaar,
        "leden_geselecteerd": geselecteerd,
    })

@login_required
@permission_required("bedieningen.change_bediening", raise_exception=True)
def bediening_bewerk(request, pk):
    b = get_object_or_404(Bediening, pk=pk)

    if request.method == "POST":
        form = BedieningForm(request.POST, instance=b)
        if form.is_valid():
            gekozen = form.cleaned_data.get("leden") or []
            with transaction.atomic():
                b = form.save()
                _sync_deelnemers(b, gekozen)
            messages.success(request, "Bediening opgeslagen.")
            return redirect("bedieningen:bediening_bewerk", pk=pk)
    else:
        form = BedieningForm(instance=b)

    leden_qs = _leden_queryset_from_form(form)
    selected_ids = _selected_ids_for_form(request, form)
    beschikbaar, geselecteerd = _split_leden_lists(leden_qs, selected_ids)

    return render(request, "bedieningen/form.html", {
        "form": form,
        "mode": "bewerken",
        "bediening": b,
        "leden_beschikbaar": beschikbaar,
        "leden_geselecteerd": geselecteerd,
    })
    
@login_required
@permission_required("bedieningen.view_bediening", raise_exception=True)
def bediening_kaart(request, pk):
    b = get_object_or_404(Bediening, pk=pk)
    deelnemers = b.deelnemers.select_related("lid").order_by("lid__achternaam", "lid__voornaam")
    return render(request, "bedieningen/_kaart.html", {"b": b, "deelnemers": deelnemers})

