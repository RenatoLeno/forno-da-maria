"""
Formulários da padaria. O Django valida os dados e mostra os erros sozinho.
"""
from datetime import datetime, time, timedelta

from django import forms
from django.conf import settings
from django.utils import timezone

from .models import Avaliacao, Pedido


def horarios_de_funcionamento():
    """Horários de 30 em 30 minutos, das 6h30 às 20h."""
    horarios = []
    atual = datetime.combine(datetime.today(), time(6, 30))
    fim = datetime.combine(datetime.today(), time(20, 0))
    while atual <= fim:
        horarios.append(atual.time())
        atual += timedelta(minutes=30)
    return horarios


def vagas_no_horario(data, horario):
    ocupados = (
        Pedido.objects.filter(data_agendada=data, horario_agendado=horario)
        .exclude(status=Pedido.Status.CANCELADO)
        .count()
    )
    return settings.PADARIA_LIMITE_PEDIDOS_POR_HORARIO - ocupados


class PedidoForm(forms.ModelForm):
    horario_agendado = forms.TypedChoiceField(
        label="Horário",
        coerce=lambda valor: datetime.strptime(valor, "%H:%M").time(),
        choices=[(h.strftime("%H:%M"), h.strftime("%H:%M")) for h in horarios_de_funcionamento()],
    )

    class Meta:
        model = Pedido
        fields = ["nome_cliente", "telefone", "tipo", "endereco", "data_agendada", "horario_agendado", "observacoes"]
        widgets = {
            "nome_cliente": forms.TextInput(attrs={"placeholder": "Como podemos te chamar?"}),
            "telefone": forms.TextInput(attrs={"placeholder": "(61) 90000-0000"}),
            "tipo": forms.RadioSelect,
            "endereco": forms.TextInput(attrs={"placeholder": "Rua, número e complemento"}),
            "data_agendada": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "observacoes": forms.Textarea(attrs={"rows": 3, "placeholder": "Ex.: pão bem moreninho, sem cebola..."}),
        }

    def clean(self):
        dados = super().clean()
        tipo = dados.get("tipo")
        data = dados.get("data_agendada")
        horario = dados.get("horario_agendado")

        if tipo == Pedido.Tipo.ENTREGA and not dados.get("endereco"):
            self.add_error("endereco", "Informe o endereço para a entrega.")

        if data and horario:
            agora = timezone.localtime()
            momento = timezone.make_aware(datetime.combine(data, horario))
            minimo = agora + timedelta(minutes=settings.PADARIA_ANTECEDENCIA_MINUTOS)
            if momento < minimo:
                self.add_error(
                    "horario_agendado",
                    f"Escolha um horário com pelo menos {settings.PADARIA_ANTECEDENCIA_MINUTOS} minutos de antecedência.",
                )
            elif vagas_no_horario(data, horario) <= 0:
                self.add_error(
                    "horario_agendado",
                    "Este horário já está lotado. Escolha outro para não pegar fila.",
                )
        return dados


class AcompanharForm(forms.Form):
    codigo = forms.CharField(
        label="Código do pedido",
        max_length=6,
        widget=forms.TextInput(attrs={"placeholder": "Ex.: K7M2QX", "autocomplete": "off"}),
    )

    def clean_codigo(self):
        return self.cleaned_data["codigo"].strip().upper()


class AvaliacaoForm(forms.ModelForm):
    nota = forms.TypedChoiceField(
        coerce=int,
        choices=[(n, "★" * n) for n in range(5, 0, -1)],
        widget=forms.RadioSelect,
    )

    class Meta:
        model = Avaliacao
        fields = ["produto", "nome", "nota", "comentario", "teve_problema"]
        widgets = {
            "comentario": forms.Textarea(attrs={"rows": 3, "placeholder": "Conte como estava o produto"}),
        }
