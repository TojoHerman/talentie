from django import template
register = template.Library()

@register.simple_tag
def cell_get(cell_dict, lid_id, dag_id):
    """
    Lookup convenience for a dict keyed by (lid_id, dag_id).
    Usage in template: {% cell_get cell l.id d.id as a %}
    """
    try:
        return cell_dict.get((lid_id, dag_id))
    except Exception:
        return None
    
@register.filter
def get_item(d, key):
    try:
        return d.get(key)
    except Exception:
        return None
