
from django.db import migrations


def migrar_ingredientes(apps, schema_editor):
    Receita = apps.get_model('receitas', 'Receita')
    Receita = apps.get_model(
        'receitas',
        'Receita'
    )

    banco = schema_editor.connection.alias

    relacoes = (
        ReceitaIngrediente.objects.using(banco)
        .select_related('ingrediente', 'receita')
        .order_by('receita_id', 'id')
    )

    for relacao in relacoes:
        receita = Receita.objects.using(banco).get(
            pk=relacao.receita_id
        )

        nome = relacao.ingrediente.nome
        quantidade = relacao.quantidade.strip()

        linha = f'{nome} — {quantidade}' if quantidade else nome

        texto_atual = (receita.ingredientes_texto or '').strip()

        if texto_atual == '1':
            receita.ingredientes_texto = linha

        elif linha not in texto_atual:
            receita.ingredientes_texto = (
                f'{texto_atual}\n{linha}'
                if texto_atual else linha
            )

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
