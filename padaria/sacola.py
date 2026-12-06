"""
Sacola de compras guardada na sessão do navegador.

Não exige login: o cliente monta o pedido e só informa nome e telefone no final.
"""
from decimal import Decimal

from .models import Produto

CHAVE_SESSAO = "sacola"


class Sacola:
    def __init__(self, request):
        self.session = request.session
        self.itens = self.session.get(CHAVE_SESSAO, {})  # {"id_produto": quantidade}

    def _salvar(self):
        self.session[CHAVE_SESSAO] = self.itens
        self.session.modified = True

    def adicionar(self, produto, quantidade=1):
        chave = str(produto.id)
        self.itens[chave] = self.itens.get(chave, 0) + int(quantidade)
        self._salvar()

    def alterar(self, produto, quantidade):
        chave = str(produto.id)
        if int(quantidade) <= 0:
            self.itens.pop(chave, None)
        else:
            self.itens[chave] = int(quantidade)
        self._salvar()

    def remover(self, produto):
        self.itens.pop(str(produto.id), None)
        self._salvar()

    def limpar(self):
        self.itens = {}
        self._salvar()

    def linhas(self):
        """Devolve os produtos com quantidade e subtotal, prontos para o template."""
        produtos = Produto.objects.filter(id__in=self.itens.keys())
        for produto in produtos:
            quantidade = self.itens[str(produto.id)]
            yield {
                "produto": produto,
                "quantidade": quantidade,
                "subtotal": produto.preco * quantidade,
            }

    @property
    def quantidade_total(self):
        return sum(self.itens.values())

    @property
    def total(self):
        return sum((linha["subtotal"] for linha in self.linhas()), Decimal("0.00"))

    def __len__(self):
        return self.quantidade_total
