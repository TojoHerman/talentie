from django import template
register = template.Library()

@register.filter(name="add_class")
def add_class(field, css):
    """Usage: {{ form.field|add_class:'my-class' }}"""
    attrs = field.field.widget.attrs.copy()
    # merge classes
    current = attrs.get("class", "")
    attrs["class"] = (current + " " + css).strip()
    return field.as_widget(attrs=attrs)
