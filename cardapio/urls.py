
from django.urls import path
from . import views

app_name = 'cardapio'

urlpatterns = [
    path('', views.meu_cardapio, name='meu_cardapio'),
    path(
        'salvar/',
        views.salvar_refeicao,
        name='salvar_refeicao'
    ),
]
