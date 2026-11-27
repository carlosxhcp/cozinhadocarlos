
from django.conf import settings
from django.db import models


class ListaCompras(models.Model):

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='listas_compras'
    )

    nome = models.CharField(
        max_length=150,
        default='Minha lista',
        verbose_name='Nome da lista'
    )

    mostrar_precos = models.BooleanField(
        default=False,
        verbose_name='Mostrar preços'
    )

    data_criacao = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Lista de compras'
        verbose_name_plural = 'Listas de compras'

    def __str__(self):
        return self.nome


class ItemLista(models.Model):

    lista = models.ForeignKey(
        ListaCompras,
        on_delete=models.CASCADE,
        related_name='itens'
    )

    nome = models.CharField(
        max_length=200,
        verbose_name='Produto'
    )

    categoria = models.CharField(
        max_length=100,
        default='Outros',
        verbose_name='Categoria'
    )

    quantidade = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Quantidade'
    )

    preco = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name='Preço unitário'
    )

    comprado = models.BooleanField(
        default=False,
        verbose_name='Comprado'
    )

    data_criacao = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Item da lista'
        verbose_name_plural = 'Itens da lista'
        ordering = ['categoria', 'comprado', 'data_criacao']

    def __str__(self):
        return self.nome
