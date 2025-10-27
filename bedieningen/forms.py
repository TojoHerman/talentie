from django import forms
from .models import Bediening
from leden.models import Lid


class BedieningForm(forms.ModelForm):
    # Non-model field so we can manage deelnemers via custom UI
    leden = forms.ModelMultipleChoiceField(
        queryset=Lid.objects.all().order_by("achternaam", "voornaam"),
        required=False,
        widget=forms.SelectMultiple(attrs={"size": 10}),
    )

    class Meta:
        model = Bediening
        fields = ["datum", "tijd", "event_naam", "locatie", "opmerkingen"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        base = (
            "w-full rounded-lg border border-gray-300 px-3 py-2 text-black "
            "focus:outline-none focus:ring-2 focus:ring-[var(--groen)]"
        )
        for name, field in self.fields.items():
            if name == "leden":
                continue  # custom UI handles styling
            field.widget.attrs.update({"class": base})

        # preselect existing deelnemers when editing
        if self.instance and self.instance.pk:
            self.fields["leden"].initial = list(
                self.instance.deelnemers.values_list("lid_id", flat=True)
            )
        else:
            self.fields["leden"].initial = []
