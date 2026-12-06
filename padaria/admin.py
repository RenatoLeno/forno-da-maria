"""
Painel administrativo: é por aqui que a Maria e a equipe cadastram produtos,
fornadas e acompanham os pedidos do dia.
"""
from django.contrib import admin
from django.utils import timezone

from .models import Avaliacao, Categoria, Fornada, ItemPedido, Pedido, Produto


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ["icone", "nome", "ordem"]
    list_display_links = ["nome"]
    list_editable = ["ordem"]
    prepopulated_fields = {"slug": ["nome"]}


class FornadaInline(admin.TabularInline):
    model = Fornada
    extra = 1


@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = ["icone", "nome", "categoria", "preco", "unidade", "disponivel", "destaque", "nota_media"]
    list_display_links = ["nome"]
    list_editable = ["preco", "disponivel", "destaque"]
    list_filter = ["categoria", "disponivel", "destaque"]
    search_fields = ["nome", "descricao"]
    prepopulated_fields = {"slug": ["nome"]}
    inlines = [FornadaInline]


@admin.register(Fornada)
class FornadaAdmin(admin.ModelAdmin):
    list_display = ["horario", "produto", "quantidade"]
    list_filter = ["produto__categoria"]


class ItemPedidoInline(admin.TabularInline):
    model = ItemPedido
    extra = 0
    readonly_fields = ["subtotal"]


@admin.action(description="Marcar como EM PREPARO")
def marcar_preparo(modeladmin, request, queryset):
    queryset.update(status=Pedido.Status.PREPARO)


@admin.action(description="Marcar como PRONTO para retirada")
def marcar_pronto(modeladmin, request, queryset):
    queryset.update(status=Pedido.Status.PRONTO)


@admin.action(description="Marcar como CONCLUÍDO")
def marcar_concluido(modeladmin, request, queryset):
    queryset.update(status=Pedido.Status.CONCLUIDO)


class HojeFilter(admin.SimpleListFilter):
    title = "agenda"
    parameter_name = "agenda"

    def lookups(self, request, model_admin):
        return [("hoje", "Somente hoje")]

    def queryset(self, request, queryset):
        if self.value() == "hoje":
            return queryset.filter(data_agendada=timezone.localdate())
        return queryset


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ["codigo", "nome_cliente", "tipo", "data_agendada", "horario_agendado", "status", "total"]
    list_editable = ["status"]
    list_filter = [HojeFilter, "status", "tipo", "data_agendada"]
    search_fields = ["codigo", "nome_cliente", "telefone"]
    readonly_fields = ["codigo", "criado_em", "subtotal", "total"]
    inlines = [ItemPedidoInline]
    actions = [marcar_preparo, marcar_pronto, marcar_concluido]


@admin.register(Avaliacao)
class AvaliacaoAdmin(admin.ModelAdmin):
    list_display = ["produto", "nota", "nome", "teve_problema", "criado_em"]
    list_filter = ["teve_problema", "nota", "produto"]
    search_fields = ["comentario", "nome"]
