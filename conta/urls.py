from django.urls import path
from . import views

app_name = 'conta'

urlpatterns = [
    path('login/', views.ContaLoginView.as_view(), name='login'),
    path('cadastro/', views.cadastro, name='cadastro'),
    path('perfil/', views.perfil, name='perfil'),
    path('sair/', views.sair, name='sair'),
]