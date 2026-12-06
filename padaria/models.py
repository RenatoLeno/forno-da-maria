"""
Models (camada M do padrão MTV) da padaria Forno da Maria.

Cada classe vira uma tabela no banco de dados SQLite.
"""
import secrets
from decimal import Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse


class Categoria(models.Model):
    nome = models.CharField(max_length=60)
    slug = models.SlugField(unique=True)
    icone = models.CharField("ícone (emoji)", max_length=8, default="🥖")
    ordem = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["ordem", "nome"]
        verbose_name = "categoria"
        verbose_name_plural = "categorias"

    def __str__(self):
        return self.nome


class Produto(models.Model):
    UNIDADES = [
        ("un", "unidade"),
        ("kg", "quilo"),
        ("dz", "dúzia"),
        ("pct", "pacote"),
    ]

    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT, related_name="produtos")
    nome = models.CharField(max_length=80)
    slug = models.SlugField(unique=True)
    descricao = models.TextField("descrição", blank=True)
    icone = models.CharField("ícone (emoji)", max_length=8, default="🍞")
    preco = models.DecimalField("preço", max_digits=7, decimal_places=2)
    unidade = models.CharField(max_length=3, choices=UNIDADES, default="un")
    disponivel = models.BooleanField("disponível hoje", default=True)
    destaque = models.BooleanField(default=False)

    class Meta:
        ordering = ["categoria__ordem", "nome"]
        verbose_name = "produto"
        verbose_name_plural = "produtos"

    def __str__(self):
        return self.nome

    def get_absolute_url(self):
        return reverse("padaria:produto", args=[self.slug])

    @property
    def nota_media(self):
        media = self.avaliacoes.aggregate(m=models.Avg("nota"))["m"]
        return round(media, 1) if media else None


class Fornada(models.Model):
    """Horários em que um produto sai quentinho do forno."""

    produto = models.ForeignKey(Produto, on_delete=models.CASCADE, related_name="fornadas")
    horario = models.TimeField("horário")
    quantidade = models.PositiveIntegerField(default=30)

    class Meta:
        ordering = ["horario"]
        verbose_name = "fornada"
        verbose_name_plural = "fornadas"

    def __str__(self):
        return f"{self.produto} às {self.horario:%H:%M}"


def gerar_codigo():
    """Código curto e fácil de ditar no balcão (sem 0/O, 1/I)."""
    alfabeto = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    return "".join(secrets.choice(alfabeto) for _ in range(6))


class Pedido(models.Model):
    class Tipo(models.TextChoices):
        RETIRADA = "RET", "Retirada no balcão expresso"
        ENTREGA = "ENT", "Entrega no bairro"

    class Status(models.TextChoices):
        RECEBIDO = "REC", "Recebido"
        PREPARO = "PRE", "Em preparo"
        PRONTO = "PRO", "Pronto"
        SAIU = "SAI", "Saiu para entrega"
        CONCLUIDO = "CON", "Concluído"
        CANCELADO = "CAN", "Cancelado"

    # Ordem das etapas mostrada na linha do tempo de acompanhamento
    ETAPAS_RETIRADA = [Status.RECEBIDO, Status.PREPARO, Status.PRONTO, Status.CONCLUIDO]
    ETAPAS_ENTREGA = [Status.RECEBIDO, Status.PREPARO, Status.SAIU, Status.CONCLUIDO]

    codigo = models.CharField("código", max_length=6, unique=True, default=gerar_codigo, editable=False)
    nome_cliente = models.CharField("nome", max_length=80)
    telefone = models.CharField(max_length=20)
    tipo = models.CharField(max_length=3, choices=Tipo.choices, default=Tipo.RETIRADA)
    endereco = models.CharField("endereço", max_length=150, blank=True)
    data_agendada = models.DateField("data")
    horario_agendado = models.TimeField("horário")
    observacoes = models.TextField("observações", blank=True)
    status = models.CharField(max_length=3, choices=Status.choices, default=Status.RECEBIDO)
    taxa_entrega = models.DecimalField(max_digits=6, decimal_places=2, default=Decimal("0.00"))
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["data_agendada", "horario_agendado"]
        verbose_name = "pedido"
        verbose_name_plural = "pedidos"

    def __str__(self):
        return f"Pedido {self.codigo} — {self.nome_cliente}"

    @property
    def subtotal(self):
        if not self.pk:
            return Decimal("0.00")
        return sum((item.subtotal for item in self.itens.all()), Decimal("0.00"))

    @property
    def total(self):
        return self.subtotal + self.taxa_entrega

    def etapas(self):
        """Lista de (rótulo, situação) usada para desenhar a linha do tempo."""
        sequencia = self.ETAPAS_ENTREGA if self.tipo == self.Tipo.ENTREGA else self.ETAPAS_RETIRADA
        if self.status == self.Status.CANCELADO:
            return [(self.Status.CANCELADO.label, "atual")]
        atual = sequencia.index(self.status) if self.status in sequencia else 0
        resultado = []
        for i, etapa in enumerate(sequencia):
            situacao = "feita" if i < atual else "atual" if i == atual else "pendente"
            resultado.append((etapa.label, situacao))
        return resultado


class ItemPedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name="itens")
    produto = models.ForeignKey(Produto, on_delete=models.PROTECT)
    quantidade = models.PositiveIntegerField(default=1)
    preco_unitario = models.DecimalField(max_digits=7, decimal_places=2)

    class Meta:
        verbose_name = "item do pedido"
        verbose_name_plural = "itens do pedido"

    def __str__(self):
        return f"{self.quantidade} × {self.produto}"

    @property
    def subtotal(self):
        if self.preco_unitario is None or self.quantidade is None:
            return Decimal("0.00")
        return self.preco_unitario * self.quantidade


class Avaliacao(models.Model):
    """Retorno dos clientes sobre a qualidade — ajuda a Maria a melhorar o pão."""

    produto = models.ForeignKey(Produto, on_delete=models.CASCADE, related_name="avaliacoes")
    nome = models.CharField(max_length=80)
    nota = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comentario = models.TextField("comentário", blank=True)
    teve_problema = models.BooleanField("o produto veio com problema", default=False)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-criado_em"]
        verbose_name = "avaliação"
        verbose_name_plural = "avaliações"

    def __str__(self):
        return f"{self.produto} — {self.nota}★ por {self.nome}"
