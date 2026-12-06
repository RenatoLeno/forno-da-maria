from .sacola import Sacola


def sacola(request):
    """Disponibiliza {{ itens_na_sacola }} em todos os templates (ícone do menu)."""
    return {"itens_na_sacola": Sacola(request).quantidade_total}
