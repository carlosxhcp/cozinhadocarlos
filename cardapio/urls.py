
from django.urls import path
from . import views

app_name = 'cardapio'

urlpatterns = [
    path('', views.meu_cardapio, name='meu_cardapio'),

    path(
        '<int:semana_id>/',
        views.meu_cardapio,
        name='semana'
    ),

    path(
        'criar/',
        views.criar_semana,
        name='criar_semana'
    ),

    path(
        'duplicar/<int:semana_id>/',
        views.duplicar_semana,
        name='duplicar_semana'
    ),

    path(
        'renomear/<int:semana_id>/',
        views.renomear_semana,
        name='renomear_semana'
    ),

    path(
        'excluir/<int:semana_id>/',
        views.excluir_semana,
        name='excluir_semana'
    ),

    path(
        'salvar/<int:semana_id>/',
        views.salvar_refeicao,
        name='salvar_refeicao'
    ),
]
