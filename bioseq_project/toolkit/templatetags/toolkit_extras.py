from django import template
from django.utils.html import escape
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter
def get_item(mapping, key):
    """{{ dict|get_item:"raktas" }}"""
    if isinstance(mapping, dict):
        return mapping.get(key)
    return None


@register.filter
def residues(sequence):
    """Kiekviena liekana nuspalvinama pagal grupę (CSS klasės r-A, r-G, ...)."""
    html = "".join(
        f'<span class="r-{escape(ch)}">{escape(ch)}</span>' if ch.isalpha() else escape(ch)
        for ch in sequence or ""
    )
    return mark_safe(html)


@register.simple_tag
def is_highlighted(highlight, i, j):
    return (i, j) in highlight
