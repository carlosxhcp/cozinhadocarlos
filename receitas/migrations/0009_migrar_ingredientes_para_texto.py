
from django.db import migrations


def migrar_ingredientes(apps, schema_editor):
    Receita = apps.get_model('receitas', 'Receita')
    ReceitaIngrediente = apps.get_model(
        'receitas',
        'ReceitaIngrediente'
    )

    banco = schema_editor.connection.alias

    relacoes = (
        ReceitaIngrediente.objects.using(banco)
        .select_related('ingrediente')
        .order_by('receita_id', 'id')
    )

    receitas_atualizadas = {}

    for relacao in relacoes:
        receita_id = relacao.receita_id

        if receita_id not in receitas_atualizadas:
            receitas_atualizadas[receita_id] = (
                Receita.objects.using(banco).get(pk=receita_id)
            )

        receita = receitas_atualizadas[receita_id]

        nome = relacao.ingrediente.nome
        quantidade = (relacao.quantidade or '').strip()

        linha = f'{nome} — {quantidade}' if quantidade else nome

        texto_atual = (receita.ingredientes_texto or '').strip()

        if texto_atual == '1':
            receita.ingredientes_texto = linha

        elif linha not in texto_atual.splitlines():
            receita.ingredientes_texto = (
                f'{texto_atual}\n{linha}'
                if texto_atual else linha
            )

    for receita in receitas_atualizadas.values():
        receita.save(
            using=banco,
            update_fields=['ingredientes_texto']
        )


class Migration(migrations.Migration):

    dependencies = [
        ('receitas', '0008_receita_ingredientes_texto'),
        ('ingredientes', '0002_ingrediente_categoria_ingrediente_unidade_sugerida'),
    ]

    operations = [
        migrations.RunPython(
            migrar_ingredientes,
            migrations.RunPython.noop
        ),
    ]
