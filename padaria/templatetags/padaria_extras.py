from decimal import Decimal

from django import template

register = template.Library()


@register.filter
def reais(valor):
    """Formata 1234.5 como 'R$ 1.234,50'."""
    try:
        valor = Decimal(valor)
    except Exception:
        return valor
    texto = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


@register.filter
def estrelas(nota):
    """Transforma 4 em '★★★★☆'."""
    try:
        nota = int(round(float(nota)))
    except (TypeError, ValueError):
        return ""
    return "★" * nota + "☆" * (5 - nota)
