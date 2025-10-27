from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Sum, Q
from django.shortcuts import render, redirect, get_object_or_404
from django.http import QueryDict
from django.utils import timezone
from .models import Transactie
from .forms import TransactieForm, FilterForm

@login_required
@permission_required("financien.view_transactie", raise_exception=False)
def transactie_lijst(request):
    if request.GET:
        data = request.GET
    else:
        today = timezone.localdate()
        data = QueryDict(mutable=True)
        data.update({"maand": str(today.month), "jaar": str(today.year)})
    form = FilterForm(data)
    qs = Transactie.objects.all()

    geselecteerde_maand = None
    geselecteerde_jaar = None

    if form.is_valid():
        maand = form.cleaned_data.get("maand")
        jaar = form.cleaned_data.get("jaar")
        van = form.cleaned_data.get("van")
        tot = form.cleaned_data.get("tot")
        typ = form.cleaned_data.get("type")
        cat = form.cleaned_data.get("categorie")
        q = form.cleaned_data.get("q")
        if van: qs = qs.filter(datum__gte=van)
        if tot: qs = qs.filter(datum__lte=tot)
        if typ: qs = qs.filter(type=typ)
        if cat: qs = qs.filter(categorie=cat)
        if jaar:
            geselecteerde_jaar = jaar
            qs = qs.filter(datum__year=int(jaar))
        if maand:
            qs = qs.filter(datum__month=int(maand))
            geselecteerde_maand = dict(form.fields["maand"].choices).get(maand, maand)
        if q:
            qs = qs.filter(
                Q(omschrijving__icontains=q) |
                Q(bediening__event_naam__icontains=q) |
                Q(lid__voornaam__icontains=q) |
                Q(lid__achternaam__icontains=q)
            )

    # KPIs
    inkomsten = qs.filter(type=Transactie.INKOMST).aggregate(s=Sum("bedrag_srd"))["s"] or 0
    uitgaven = qs.filter(type=Transactie.UITGAVE).aggregate(s=Sum("bedrag_srd"))["s"] or 0
    saldo = (inkomsten or 0) - (uitgaven or 0)

    paginator = Paginator(qs, 15)
    page = request.GET.get("page")
    transacties = paginator.get_page(page)

    return render(request, "financien/lijst.html", {
        "form": form,
        "transacties": transacties,
        "inkomsten": inkomsten,
        "uitgaven": uitgaven,
        "saldo": saldo,
        "geselecteerde_maand": geselecteerde_maand,
        "geselecteerde_jaar": geselecteerde_jaar,
    })

@login_required
@permission_required("financien.add_transactie", raise_exception=True)
def transactie_nieuw(request):
    if request.method == "POST":
        form = TransactieForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            t = form.save(commit=False)
            t.aangemaakt_door = request.user
            t.save()
            messages.success(request, "Transactie opgeslagen.")
            return redirect("financien:transactie_lijst")
    else:
        init = {}
        # prefill from Bedieningen link, e.g. /financien/nieuw/?bediening=ID&bedrag=1500
        if request.GET.get("bediening"):
            init["bediening"] = request.GET.get("bediening")
        if request.GET.get("bedrag"):
            init["bedrag_srd"] = request.GET.get("bedrag")
        form = TransactieForm(initial=init, user=request.user)
    return render(request, "financien/form.html", {"form": form, "mode": "nieuw"})

@login_required
@permission_required("financien.change_transactie", raise_exception=True)
def transactie_bewerk(request, pk):
    t = get_object_or_404(Transactie, pk=pk)
    if request.method == "POST":
        form = TransactieForm(request.POST, request.FILES, instance=t, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Transactie bijgewerkt.")
            return redirect("financien:transactie_lijst")
    else:
        form = TransactieForm(instance=t, user=request.user)
    return render(request, "financien/form.html", {"form": form, "mode": "bewerken", "t": t})
