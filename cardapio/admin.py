
from django.contrib import admin
from .models import RefeicaoCardapio


@admin.register(RefeicaoCardapio)
class RefeicaoCardapioAdmin(admin.ModelAdmin):

    list_display = (
        'usuario',
        'dia_semana',
        'tipo_refeicao',
        'receita',
        'data_atualizacao',
    )

    list_filter = (
        'dia_semana',
        'tipo_refeicao',
    )

    search_fields = (
        'usuario__username',
        'usuario__email',
        'receita__nome',
    )

    list_select_related = (
        'usuario',
        'receita',
    )
