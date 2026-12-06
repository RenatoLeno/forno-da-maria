# 🥖 Forno da Maria — site de encomendas para padaria (Django)

Trabalho da disciplina de desenvolvimento web com framework (IESB).
Site feito em **Python + Django** (padrão MTV: Model–Template–View) para a padaria
da diretora Maria, que enfrentava **filas longas** e clientes que **precisavam ir até
a loja** para comprar.

## Como o site resolve os problemas da padaria

| Problema | Solução no site |
|---|---|
| Filas longas no balcão | Pedido online com **horário agendado de retirada**. Cada horário aceita no máximo 5 pedidos (configurável), e a retirada é feita no **Balcão Expresso** só com o código do pedido. |
| Cliente precisa ir até a padaria | Opção de **entrega no bairro**, com taxa fixa. |
| Pão "passado" / perda de qualidade | Quadro **"Saindo do forno"** com os horários das fornadas: o cliente agenda a retirada para a hora em que o pão sai quente. |
| Perda de clientes e de credibilidade | **Avaliações** com nota de 1 a 5 e a opção "o produto veio com problema", que aparece filtrável no painel da diretora. |
| Cliente sem saber se o pedido está pronto | Página **Acompanhar pedido**, com linha do tempo (Recebido → Em preparo → Pronto → Concluído). |
| Gestão do dia a dia | **Painel administrativo** do Django: produtos, preços, disponibilidade, fornadas e pedidos do dia, com ações em lote ("marcar como pronto"). |

## Funcionalidades

- Página inicial com próximas fornadas, passo a passo e produtos em destaque
- Cardápio com filtro por categoria e busca
- Página de cada produto com horários de fornada e avaliações
- Sacola de compras (guardada na sessão, sem precisar criar conta)
- Finalização do pedido com validação de antecedência mínima e de horário lotado
- Código de pedido de 6 caracteres, fácil de ditar no balcão
- Acompanhamento do pedido pelo código
- Avaliação de produtos
- Painel administrativo personalizado
- Testes automatizados (`python manage.py test`)

## Estrutura

```
forno_da_maria/
├── config/                 # configurações do projeto (settings, urls)
├── padaria/                # app principal
│   ├── models.py           # Categoria, Produto, Fornada, Pedido, ItemPedido, Avaliacao
│   ├── views.py            # regras de cada página
│   ├── forms.py            # formulários com validação
│   ├── sacola.py           # sacola de compras na sessão
│   ├── admin.py            # painel da padaria
│   ├── urls.py             # rotas do app
│   ├── templates/padaria/  # páginas HTML (templates)
│   ├── static/padaria/css/ # estilo do site
│   ├── templatetags/       # filtros |reais e |estrelas
│   ├── management/commands/popular_padaria.py  # dados de exemplo
│   └── tests.py
├── manage.py
└── requirements.txt
```

## Como rodar

Pré-requisito: Python 3.10 ou mais novo.

```bash
# 1. criar e ativar o ambiente virtual
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/macOS

# 2. instalar o Django
pip install -r requirements.txt

# 3. criar o banco de dados
python manage.py makemigrations padaria
python manage.py migrate

# 4. cadastrar produtos de exemplo
python manage.py popular_padaria

# 5. criar o usuário do painel administrativo
python manage.py createsuperuser

# 6. iniciar o servidor
python manage.py runserver
```

Acesse:
- Site: http://127.0.0.1:8000/
- Painel administrativo: http://127.0.0.1:8000/admin/

## Configurações da padaria

Em `config/settings.py`:

```python
PADARIA_LIMITE_PEDIDOS_POR_HORARIO = 5   # pedidos por horário de retirada
PADARIA_ANTECEDENCIA_MINUTOS = 30        # antecedência mínima do agendamento
PADARIA_TAXA_ENTREGA = "6.00"            # taxa de entrega no bairro
```
