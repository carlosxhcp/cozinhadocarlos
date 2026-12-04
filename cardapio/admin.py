
from django.contrib import admin
from .models import CardapioSemana, RefeicaoCardapio


class RefeicaoCardapioInline(admin.TabularInline):
    model = RefeicaoCardapio
    extra = 0


@admin.register(CardapioSemana)
class CardapioSemanaAdmin(admin.ModelAdmin):
    list_display = (
        'nome',
        'usuario',
        'ativa',
        'data_criacao',
        'data_atualizacao',
    )

    list_filter = ('ativa', 'data_criacao')

    search_fields = (
        'nome',
        'usuario__username',
        'usuario__email',
    )

    inlines = [RefeicaoCardapioInline]


@admin.register(RefeicaoCardapio)
class RefeicaoCardapioAdmin(admin.ModelAdmin):
    list_display = (
        'usuario',
        'semana',
        'dia_semana',
        'tipo_refeicao',
        'receita',
        'data_atualizacao',
    )

    list_filter = (
        'semana',
        'dia_semana',
        'tipo_refeicao',
    )

    search_fields = (
        'usuario__username',
        'usuario__email',
        'semana__nome',
        'receita__nome',
    )

    list_select_related = (
        'usuario',
        'semana',
        'receita',
    )
