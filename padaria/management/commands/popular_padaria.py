"""
Comando para preencher o banco com produtos de exemplo:

    python manage.py popular_padaria
"""
from datetime import time
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils.text import slugify

from padaria.models import Categoria, Fornada, Produto

CATALOGO = {
    ("Pães", "🥖"): [
        ("Pão francês", "🥖", "0.90", "un", "Casquinha crocante e miolo macio. O campeão da casa.", True,
         ["06:30", "09:00", "11:30", "16:00", "17:30"]),
        ("Pão de fermentação natural", "🍞", "18.00", "un", "Levain de 24 horas, casca grossa e sabor levemente ácido.", True,
         ["08:00", "15:00"]),
        ("Pão de forma integral", "🍞", "12.50", "un", "Farinha integral, aveia e mel. Fatiado na hora.", False, ["10:00"]),
        ("Pão de queijo", "🧀", "39.90", "kg", "Receita mineira com queijo meia-cura.", True, ["07:00", "10:30", "15:30"]),
    ],
    ("Doces", "🍰"): [
        ("Sonho de creme", "🍩", "6.50", "un", "Massa fofinha recheada com creme de baunilha.", True, ["09:30", "15:00"]),
        ("Bolo de cenoura com chocolate", "🍰", "32.00", "un", "Bolo inteiro com cobertura de brigadeiro.", False, []),
        ("Croissant de manteiga", "🥐", "8.90", "un", "Massa folhada laminada à mão, 27 camadas.", True, ["07:30", "14:30"]),
    ],
    ("Salgados", "🥟"): [
        ("Coxinha de frango", "🍗", "7.00", "un", "Frango desfiado com requeijão.", False, ["11:00", "16:30"]),
        ("Esfirra de carne", "🥟", "6.00", "un", "Massa aberta com carne temperada e limão.", False, ["11:00", "17:00"]),
    ],
    ("Bebidas", "☕"): [
        ("Café coado", "☕", "5.00", "un", "Grãos do cerrado mineiro, coado na hora.", False, []),
        ("Suco de laranja", "🍊", "9.00", "un", "500 ml, espremido na hora.", False, []),
    ],
}


class Command(BaseCommand):
    help = "Cadastra categorias, produtos e fornadas de exemplo."

    def handle(self, *args, **options):
        for ordem, ((nome_cat, icone_cat), produtos) in enumerate(CATALOGO.items()):
            categoria, _ = Categoria.objects.update_or_create(
                slug=slugify(nome_cat),
                defaults={"nome": nome_cat, "icone": icone_cat, "ordem": ordem},
            )
            for nome, icone, preco, unidade, descricao, destaque, fornadas in produtos:
                produto, _ = Produto.objects.update_or_create(
                    slug=slugify(nome),
                    defaults={
                        "categoria": categoria,
                        "nome": nome,
                        "icone": icone,
                        "preco": Decimal(preco),
                        "unidade": unidade,
                        "descricao": descricao,
                        "destaque": destaque,
                    },
                )
                produto.fornadas.all().delete()
                for horario in fornadas:
                    h, m = map(int, horario.split(":"))
                    Fornada.objects.create(produto=produto, horario=time(h, m))
        self.stdout.write(self.style.SUCCESS("Padaria abastecida! Rode o servidor e acesse http://127.0.0.1:8000/"))
