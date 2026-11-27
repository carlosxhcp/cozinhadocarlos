
from django.urls import path

from . import views

app_name = 'lista_compras'

urlpatterns = [
    path('', views.minha_lista, name='minha_lista'),
    path('adicionar/', views.adicionar_item, name='adicionar_item'),
    path('alternar/<int:item_id>/', views.alternar_item, name='alternar_item'),
    path('excluir/<int:item_id>/', views.excluir_item, name='excluir_item'),
    path('limpar-comprados/', views.limpar_comprados, name='limpar_comprados'),
    path('sugestoes/', views.sugerir_ingredientes, name='sugerir_ingredientes'),

    path('alternar-precos/', views.alternar_precos, name='alternar_precos'),
    path('atualizar-preco/<int:item_id>/', views.atualizar_preco, name='atualizar_preco'),
]
