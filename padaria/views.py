"""
Views (camada V do padrão MTV): recebem a requisição, consultam os models
e escolhem o template que será mostrado.
"""
from decimal import Decimal

from django.conf import settings
from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import AcompanharForm, AvaliacaoForm, PedidoForm
from .models import Categoria, Fornada, ItemPedido, Pedido, Produto
from .sacola import Sacola


def inicio(request):
    agora = timezone.localtime().time()
    proximas_fornadas = (
        Fornada.objects.filter(horario__gte=agora, produto__disponivel=True)
        .select_related("produto")[:4]
    )
    contexto = {
        "destaques": Produto.objects.filter(destaque=True, disponivel=True)[:4],
        "proximas_fornadas": proximas_fornadas,
        "categorias": Categoria.objects.all(),
    }
    return render(request, "padaria/inicio.html", contexto)


def cardapio(request, categoria_slug=None):
    produtos = Produto.objects.select_related("categoria")
    categoria = None
    if categoria_slug:
        categoria = get_object_or_404(Categoria, slug=categoria_slug)
        produtos = produtos.filter(categoria=categoria)

    busca = request.GET.get("q", "").strip()
    if busca:
        produtos = produtos.filter(Q(nome__icontains=busca) | Q(descricao__icontains=busca))

    contexto = {
        "produtos": produtos,
        "categorias": Categoria.objects.all(),
        "categoria_atual": categoria,
        "busca": busca,
    }
    return render(request, "padaria/cardapio.html", contexto)


def produto(request, slug):
    item = get_object_or_404(Produto, slug=slug)
    contexto = {
        "produto": item,
        "fornadas": item.fornadas.all(),
        "avaliacoes": item.avaliacoes.all()[:5],
    }
    return render(request, "padaria/produto.html", contexto)


# ---------------------------------------------------------------- sacola
@require_POST
def sacola_adicionar(request, produto_id):
    item = get_object_or_404(Produto, id=produto_id, disponivel=True)
    quantidade = max(1, int(request.POST.get("quantidade", 1)))
    Sacola(request).adicionar(item, quantidade)
    messages.success(request, f"{item.nome} foi para a sacola.")
    proximo = request.POST.get("proximo", "")
    if proximo and url_has_allowed_host_and_scheme(proximo, allowed_hosts={request.get_host()}):
        return redirect(proximo)
    return redirect("padaria:sacola")


@require_POST
def sacola_alterar(request, produto_id):
    item = get_object_or_404(Produto, id=produto_id)
    Sacola(request).alterar(item, request.POST.get("quantidade", 0))
    return redirect("padaria:sacola")


@require_POST
def sacola_remover(request, produto_id):
    item = get_object_or_404(Produto, id=produto_id)
    Sacola(request).remover(item)
    messages.info(request, f"{item.nome} saiu da sacola.")
    return redirect("padaria:sacola")


def sacola(request):
    carrinho = Sacola(request)
    return render(request, "padaria/sacola.html", {"linhas": list(carrinho.linhas()), "total": carrinho.total})


# ---------------------------------------------------------------- pedido
def finalizar(request):
    carrinho = Sacola(request)
    if not carrinho.itens:
        messages.warning(request, "Sua sacola está vazia. Escolha algo no cardápio primeiro.")
        return redirect("padaria:cardapio")

    if request.method == "POST":
        form = PedidoForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                pedido = form.save(commit=False)
                if pedido.tipo == Pedido.Tipo.ENTREGA:
                    pedido.taxa_entrega = Decimal(settings.PADARIA_TAXA_ENTREGA)
                pedido.save()
                for linha in carrinho.linhas():
                    ItemPedido.objects.create(
                        pedido=pedido,
                        produto=linha["produto"],
                        quantidade=linha["quantidade"],
                        preco_unitario=linha["produto"].preco,
                    )
            carrinho.limpar()
            return redirect("padaria:pedido", codigo=pedido.codigo)
    else:
        form = PedidoForm(initial={"data_agendada": timezone.localdate()})

    contexto = {
        "form": form,
        "linhas": list(carrinho.linhas()),
        "total": carrinho.total,
        "taxa_entrega": Decimal(settings.PADARIA_TAXA_ENTREGA),
        "limite_por_horario": settings.PADARIA_LIMITE_PEDIDOS_POR_HORARIO,
    }
    return render(request, "padaria/finalizar.html", contexto)


def pedido(request, codigo):
    item = get_object_or_404(Pedido.objects.prefetch_related("itens__produto"), codigo=codigo.upper())
    return render(request, "padaria/pedido.html", {"pedido": item})


def acompanhar(request):
    form = AcompanharForm(request.GET or None)
    if form.is_valid():
        codigo = form.cleaned_data["codigo"]
        if Pedido.objects.filter(codigo=codigo).exists():
            return redirect("padaria:pedido", codigo=codigo)
        form.add_error("codigo", "Não encontramos um pedido com esse código.")
    return render(request, "padaria/acompanhar.html", {"form": form})


def avaliar(request):
    inicial = {}
    if request.GET.get("produto"):
        inicial["produto"] = request.GET["produto"]
    form = AvaliacaoForm(request.POST or None, initial=inicial)
    if request.method == "POST" and form.is_valid():
        avaliacao = form.save()
        messages.success(request, "Obrigado! A Maria lê todas as avaliações.")
        return redirect(avaliacao.produto.get_absolute_url())
    return render(request, "padaria/avaliar.html", {"form": form})
