from django import forms
from .models import Lid
from django.utils import timezone

class LidForm(forms.ModelForm):
    # Use the exact model field names + allow two input formats
    geboortedatum = forms.DateField(
        required=False,
        input_formats=["%Y-%m-%d", "%d/%m/%Y"],
        widget=forms.DateInput(attrs={"type": "date", "placeholder": "dd/mm/jjjj"})
    )
    startdatum = forms.DateField(
        required=False,
        input_formats=["%Y-%m-%d", "%d/%m/%Y"],
        widget=forms.DateInput(attrs={"type": "date", "placeholder": "dd/mm/jjjj"})
    )

    class Meta:
        model = Lid
        fields = [
            # bestaand
            "voornaam", "achternaam", "email",
            # nieuw
            "adres", "telefoon",
            "gemeente", "leiding_gevende",
            "reden_tot_inschrijving", "wens_in_groep",
            "eerder_lid_van", "deed_in_groep",
            "bediening_in_gemeente", "dienstdagen_tijden",
            "beroep_studie",
            "burgerlijke_staat",        # hidden; set by checkboxes in the template
            "paramaribo_datum",         # shown as date input
            "handtekening_naam",        # signature-like text input
        ]
        widgets = {
            "paramaribo_datum": forms.DateInput(attrs={"type": "date"}),
            "reden_tot_inschrijving": forms.Textarea(attrs={"rows": 3}),
            "wens_in_groep": forms.Textarea(attrs={"rows": 3}),
            "deed_in_groep": forms.Textarea(attrs={"rows": 3}),
            "bediening_in_gemeente": forms.Textarea(attrs={"rows": 3}),
            "burgerlijke_staat": forms.HiddenInput(),  # we render custom checkboxes
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        base = "w-full rounded-lg border border-gray-300 px-3 py-2 text-black focus:outline-none focus:ring-2 focus:ring-[var(--groen)]"
        for f in self.fields.values():
            f.widget.attrs.update({"class": base})
        # Email expliciet niet verplicht
        if "email" in self.fields:
            self.fields["email"].required = False
        # Vandaag als default voor “Paramaribo d.d.”
        if not self.instance.pk and not (self.data.get("paramaribo_datum") or self.initial.get("paramaribo_datum")):
            self.initial["paramaribo_datum"] = timezone.localdate()