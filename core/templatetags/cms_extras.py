from django import template
from urllib.parse import urlparse

register = template.Library()

MODULE_LABELS = {
    "leden": "Leden",
    "financien": "Financiën",
    "bedieningen": "Bedieningen",
    "presentie": "Presentie",
    "contributie": "Contributie",  # UI label only
}

@register.simple_tag(takes_context=True)
def next_module_label(context):
    """Return the human label for the module in ?next=/module/..."""
    request = context.get("request")
    next_url = request.GET.get("next", "") if request else ""
    path = urlparse(next_url).path
    for slug, label in MODULE_LABELS.items():
        if path.startswith(f"/{slug}/"):
            return label
    return ""
