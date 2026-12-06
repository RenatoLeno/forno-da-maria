"""
Gera as páginas do site (com sacola, pedido e painel preenchidos) para tirar os prints.
Rodado pelo arquivo 3_gerar_prints.bat.
"""
import os
import sys
from datetime import time, timedelta
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django  # noqa: E402

django.setup()

from django.contrib.auth import get_user_model  # noqa: E402
from django.test import Client  # noqa: E402
from django.utils import timezone  # noqa: E402

from padaria.models import Avaliacao, Pedido, Produto  # noqa: E402

SAIDA = BASE / "prints" / "html"
SAIDA.mkdir(parents=True, exist_ok=True)
SERVIDOR = "http://127.0.0.1:8000"

c = Client(HTTP_HOST="127.0.0.1")


def salvar(nome, resposta):
    html = resposta.content.decode("utf-8")
    html = html.replace("<head>", f'<head><base href="{SERVIDOR}/">', 1)
    (SAIDA / f"{nome}.html").write_text(html, encoding="utf-8")
    print("ok", nome, resposta.status_code)


# Avaliações de exemplo
pao = Produto.objects.get(slug="pao-frances")
if not pao.avaliacoes.exists():
    Avaliacao.objects.create(produto=pao, nome="Carlos", nota=5, comentario="Peguei às 17h30, saindo do forno. Perfeito!")
    Avaliacao.objects.create(produto=pao, nome="Juliana", nota=4, comentario="Muito bom, só queria mais moreninho.")

salvar("01_inicio", c.get("/"))
salvar("02_cardapio", c.get("/cardapio/"))
salvar("03_produto", c.get("/produto/pao-frances/"))

croissant = Produto.objects.get(slug="croissant-de-manteiga")
sonho = Produto.objects.get(slug="sonho-de-creme")
c.post(f"/sacola/adicionar/{pao.id}/", {"quantidade": 10})
c.post(f"/sacola/adicionar/{croissant.id}/", {"quantidade": 2})
c.post(f"/sacola/adicionar/{sonho.id}/", {"quantidade": 3})
salvar("04_sacola", c.get("/sacola/"))
salvar("05_finalizar", c.get("/finalizar/"))

amanha = timezone.localdate() + timedelta(days=1)
resposta = c.post("/finalizar/", {
    "nome_cliente": "Ana Souza",
    "telefone": "(61) 98888-1234",
    "tipo": "RET",
    "data_agendada": amanha.isoformat(),
    "horario_agendado": "17:30",
    "observacoes": "Pão bem moreninho, por favor.",
})
pedido = Pedido.objects.filter(nome_cliente="Ana Souza").latest("criado_em")
pedido.status = Pedido.Status.PREPARO
pedido.save()
salvar("06_pedido", c.get(f"/pedido/{pedido.codigo}/"))
salvar("07_acompanhar", c.get("/acompanhar/"))
salvar("08_avaliar", c.get("/avaliar/"))

# Mais alguns pedidos para o painel não ficar vazio
for nome, h, status in [("Bruno Lima", time(7, 30), "CON"), ("Carla Dias", time(9, 0), "PRO"), ("Diego Rocha", time(18, 0), "REC")]:
    if not Pedido.objects.filter(nome_cliente=nome).exists():
        p = Pedido.objects.create(nome_cliente=nome, telefone="(61) 90000-0000", data_agendada=timezone.localdate(), horario_agendado=h, status=status)
        p.itens.create(produto=pao, quantidade=6, preco_unitario=pao.preco)

admin = get_user_model().objects.get(username="maria")
c.force_login(admin)
salvar("09_admin_inicio", c.get("/admin/"))
salvar("10_admin_pedidos", c.get("/admin/padaria/pedido/"))
salvar("11_admin_produtos", c.get("/admin/padaria/produto/"))
print("Codigo do pedido de exemplo:", pedido.codigo)
