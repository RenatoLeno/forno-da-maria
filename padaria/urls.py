from django.urls import path

from . import views

app_name = "padaria"

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("cardapio/", views.cardapio, name="cardapio"),
    path("cardapio/<slug:categoria_slug>/", views.cardapio, name="cardapio_categoria"),
    path("produto/<slug:slug>/", views.produto, name="produto"),
    path("sacola/", views.sacola, name="sacola"),
    path("sacola/adicionar/<int:produto_id>/", views.sacola_adicionar, name="sacola_adicionar"),
    path("sacola/alterar/<int:produto_id>/", views.sacola_alterar, name="sacola_alterar"),
    path("sacola/remover/<int:produto_id>/", views.sacola_remover, name="sacola_remover"),
    path("finalizar/", views.finalizar, name="finalizar"),
    path("pedido/<str:codigo>/", views.pedido, name="pedido"),
    path("acompanhar/", views.acompanhar, name="acompanhar"),
    path("avaliar/", views.avaliar, name="avaliar"),
]
