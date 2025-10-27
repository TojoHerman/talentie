from django import forms
from .models import Transactie, Categorie

from django import forms
from .models import Transactie, Categorie

class TransactieForm(forms.ModelForm):
    class Meta:
        model = Transactie
        fields = ["datum", "type", "categorie", "bedrag_srd", "omschrijving", "bediening", "bewijs"]

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)

        base = "w-full rounded-lg border border-gray-300 px-3 py-2 text-black focus:outline-none focus:ring-2 focus:ring-[var(--groen)]"
        for f in self.fields.values():
            f.widget.attrs.update({"class": base})

        # ⬇️ Only change 'datum' widget to an HTML5 date picker
        self.fields["datum"].widget = forms.DateInput(
            format="%Y-%m-%d",
            attrs={"type": "date", "class": base}
        )
        # Ensure POSTed value parses correctly
        self.fields["datum"].input_formats = ["%Y-%m-%d"]

        # Hints
        self.fields["bediening"].help_text = "Optioneel: koppel aan een optreden."
        # self.fields["lid"].help_text = "Optioneel: koppel aan een lid."


MONTH_CHOICES = [
    ("", "Alle maanden"),
    ("1", "Januari"),
    ("2", "Februari"),
    ("3", "Maart"),
    ("4", "April"),
    ("5", "Mei"),
    ("6", "Juni"),
    ("7", "Juli"),
    ("8", "Augustus"),
    ("9", "September"),
    ("10", "Oktober"),
    ("11", "November"),
    ("12", "December"),
]


class FilterForm(forms.Form):
    maand = forms.ChoiceField(required=False, choices=MONTH_CHOICES)
    jaar = forms.ChoiceField(required=False)
    van = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    tot = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    type = forms.ChoiceField(required=False, choices=[("", "Alle"), *Transactie.TYPE_CHOICES])
    categorie = forms.ModelChoiceField(required=False, queryset=Categorie.objects.all())
    q = forms.CharField(required=False)

    def __init__(self, *a, **k):
        super().__init__(*a, **k)

        years = (
            Transactie.objects.order_by("-datum")
            .values_list("datum__year", flat=True)
            .distinct()
        )
        if not years:
            from django.utils import timezone
            years = [timezone.localdate().year]
        self.fields["jaar"].choices = [("", "Alle jaren")] + [(str(y), str(y)) for y in years]

        base = "rounded-lg px-3 py-2 text-black"
        for f in self.fields.values():
            existing = f.widget.attrs.get("class", "")
            f.widget.attrs["class"] = (existing + " " + base).strip()
