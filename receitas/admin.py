from django.contrib import admin
from django.utils import timezone

from .models import Receita, ReceitaIngrediente


class ReceitaIngredienteInline(admin.TabularInline):
    model = ReceitaIngrediente
    extra = 1


@admin.action(description='Aprovar receitas selecionadas')
def aprovar_receitas(modeladmin, request, queryset):
    for receita in queryset:
        receita.status = 'publicada'
        receita.aprovada_por = request.user
        receita.data_aprovacao = timezone.now()
        receita.motivo_rejeicao = ''

        receita.save()


@admin.action(description='Rejeitar receitas selecionadas')
def rejeitar_receitas(modeladmin, request, queryset):
    for receita in queryset:
        receita.status = 'rejeitada'
        receita.aprovada_por = None
        receita.data_aprovacao = None

        receita.save()


@admin.register(Receita)
class ReceitaAdmin(admin.ModelAdmin):

    list_display = (
        'nome',
        'autor',
        'categoria',
        'status',
        'tempo_preparo',
        'rendimento',
        'data_criacao',
    )

    list_filter = (
        'status',
        'categoria',
        'data_criacao',
    )

    search_fields = (
        'nome',
        'descricao',
        'autor__username',
        'autor__email',
    )

    prepopulated_fields = {
        'slug': ('nome',)
    }

    inlines = [ReceitaIngredienteInline]

    ordering = ('-data_criacao',)

    actions = [
        aprovar_receitas,
        rejeitar_receitas,
    ]

    fieldsets = (
        ('Informações da receita', {
            'fields': (
                'nome',
                'slug',
                'descricao',
                'categoria',
                'imagem',
                'video_url',
            )
        }),
        ('Preparação', {
            'fields': (
                'modo_preparo',
                'tempo_preparo',
                'rendimento',
                'referencias',
            )
        }),
        ('Autoria e aprovação', {
            'fields': (
                'autor',
                'status',
                'aprovada_por',
                'data_aprovacao',
                'motivo_rejeicao',
            )
        }),
    )