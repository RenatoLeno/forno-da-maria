"""
Testes automatizados. Rode com:  python manage.py test
"""
from datetime import time, timedelta
from decimal import Decimal

from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import Categoria, Pedido, Produto


class BaseTeste(TestCase):
    def setUp(self):
        self.categoria = Categoria.objects.create(nome="Pães", slug="paes")
        self.pao = Produto.objects.create(
            categoria=self.categoria, nome="Pão francês", slug="pao-frances", preco=Decimal("0.90")
        )
        self.amanha = timezone.localdate() + timedelta(days=1)

    def dados_pedido(self, **extra):
        dados = {
            "nome_cliente": "Ana",
            "telefone": "61999999999",
            "tipo": Pedido.Tipo.RETIRADA,
            "data_agendada": self.amanha.isoformat(),
            "horario_agendado": "08:00",
        }
        dados.update(extra)
        return dados


class PaginasTeste(BaseTeste):
    def test_paginas_publicas_abrem(self):
        for nome in ["inicio", "cardapio", "sacola", "acompanhar", "avaliar"]:
            with self.subTest(pagina=nome):
                self.assertEqual(self.client.get(reverse(f"padaria:{nome}")).status_code, 200)

    def test_busca_no_cardapio(self):
        resposta = self.client.get(reverse("padaria:cardapio"), {"q": "francês"})
        self.assertContains(resposta, "Pão francês")


class SacolaEPedidoTeste(BaseTeste):
    def test_fluxo_completo_de_pedido(self):
        self.client.post(reverse("padaria:sacola_adicionar", args=[self.pao.id]), {"quantidade": 10})
        resposta = self.client.post(reverse("padaria:finalizar"), self.dados_pedido())

        pedido = Pedido.objects.get()
        self.assertRedirects(resposta, reverse("padaria:pedido", args=[pedido.codigo]))
        self.assertEqual(pedido.total, Decimal("9.00"))
        self.assertEqual(len(pedido.codigo), 6)

    def test_entrega_exige_endereco_e_cobra_taxa(self):
        self.client.post(reverse("padaria:sacola_adicionar", args=[self.pao.id]))
        resposta = self.client.post(reverse("padaria:finalizar"), self.dados_pedido(tipo=Pedido.Tipo.ENTREGA))
        self.assertContains(resposta, "Informe o endereço")

        self.client.post(
            reverse("padaria:finalizar"),
            self.dados_pedido(tipo=Pedido.Tipo.ENTREGA, endereco="Rua A, 10"),
        )
        self.assertEqual(Pedido.objects.get().taxa_entrega, Decimal("6.00"))

    @override_settings(PADARIA_LIMITE_PEDIDOS_POR_HORARIO=1)
    def test_horario_lotado_e_recusado(self):
        Pedido.objects.create(
            nome_cliente="Bia", telefone="1", data_agendada=self.amanha, horario_agendado=time(8, 0)
        )
        self.client.post(reverse("padaria:sacola_adicionar", args=[self.pao.id]))
        resposta = self.client.post(reverse("padaria:finalizar"), self.dados_pedido())
        self.assertContains(resposta, "lotado")

    def test_acompanhar_por_codigo(self):
        pedido = Pedido.objects.create(
            nome_cliente="Caio", telefone="1", data_agendada=self.amanha, horario_agendado=time(9, 0)
        )
        resposta = self.client.get(reverse("padaria:acompanhar"), {"codigo": pedido.codigo.lower()})
        self.assertRedirects(resposta, reverse("padaria:pedido", args=[pedido.codigo]))
