
from django.contrib import admin, messages
from django.utils import timezone

from .models import Receita, ReceitaIngrediente


class ReceitaIngredienteInline(admin.TabularInline):
    model = ReceitaIngrediente
    extra = 1


@admin.action(description='Aprovar receitas selecionadas')
def aprovar_receitas(modeladmin, request, queryset):
    total = 0

    for receita in queryset:
        receita.status = 'publicada'
        receita.aprovada_por = request.user
        receita.data_aprovacao = timezone.now()
        receita.motivo_rejeicao = ''
        receita.save()

        total += 1

    modeladmin.message_user(
        request,
        f'{total} receita(s) aprovada(s) e publicada(s).',
        messages.SUCCESS
    )


@admin.action(description='Rejeitar receitas selecionadas')
def rejeitar_receitas(modeladmin, request, queryset):
    total = 0

    for receita in queryset:
        receita.status = 'rejeitada'
        receita.aprovada_por = None
        receita.data_aprovacao = None
        receita.save()

        total += 1

    modeladmin.message_user(
        request,
        f'{total} receita(s) rejeitada(s). '
        'Abra cada receita para preencher o motivo da rejeição.',
        messages.WARNING
    )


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
        'autor__first_name',
        'autor__last_name',
        'autor__email',
    )

    prepopulated_fields = {
        'slug': ('nome',)
    }

    inlines = [ReceitaIngredienteInline]

    ordering = ('-data_criacao',)

    list_per_page = 25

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
                'ingredientes_texto',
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
