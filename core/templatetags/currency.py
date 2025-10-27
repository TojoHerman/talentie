from django import template
register = template.Library()

@register.filter
def srd(value):
    try:
        return f"SRD {float(value):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except Exception:
        return value
