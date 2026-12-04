
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from receitas.models import Receita
from .models import CardapioSemana, RefeicaoCardapio


def obter_semana_inicial(usuario):
    """
    Recupera ou cria o primeiro cardápio do usuário.
    Também associa as refeições antigas que ainda não possuem semana.
    """

    semana = CardapioSemana.objects.filter(
        usuario=usuario,
        ativa=True
    ).first()

    if not semana:
        semana = CardapioSemana.objects.filter(
            usuario=usuario
        ).first()

    if not semana:
        semana = CardapioSemana.objects.create(
            usuario=usuario,
            nome='Meu primeiro cardápio',
            ativa=True
        )

    # Preserva os registros do sistema antigo.
    RefeicaoCardapio.objects.filter(
        usuario=usuario,
        semana__isnull=True
    ).update(semana=semana)

    return semana


@login_required
def meu_cardapio(request, semana_id=None):

    usuario = request.user

    # Garante que o usuário tenha pelo menos um cardápio.
    obter_semana_inicial(usuario)

    semanas = CardapioSemana.objects.filter(
        usuario=usuario
    )

    if semana_id:
        semana_atual = get_object_or_404(
            CardapioSemana,
            id=semana_id,
            usuario=usuario
        )
    else:
        semana_atual = semanas.filter(ativa=True).first()

        if not semana_atual:
            semana_atual = semanas.first()

    # Define qual semana está sendo utilizada.
    CardapioSemana.objects.filter(
        usuario=usuario
    ).exclude(
        id=semana_atual.id
    ).update(ativa=False)

    if not semana_atual.ativa:
        semana_atual.ativa = True
        semana_atual.save(update_fields=['ativa'])

    tipos = RefeicaoCardapio.TIPOS_REFEICAO
    dias = RefeicaoCardapio.DIAS_SEMANA

    refeicoes_salvas = RefeicaoCardapio.objects.filter(
        usuario=usuario,
        semana=semana_atual
    ).select_related('receita')

    refeicoes_por_dia = {
        (refeicao.dia_semana, refeicao.tipo_refeicao): refeicao
        for refeicao in refeicoes_salvas
    }

    dias_cardapio = []

    for numero, nome_dia in dias:
        refeicoes_dia = []

        for tipo, nome_tipo in tipos:
            refeicoes_dia.append({
                'tipo': tipo,
                'nome': nome_tipo,
                'refeicao': refeicoes_por_dia.get((numero, tipo)),
            })

        dias_cardapio.append({
            'numero': numero,
            'nome': nome_dia,
            'refeicoes': refeicoes_dia,
        })

    receitas = Receita.objects.filter(
        status='publicada'
    ).order_by('nome')

    total_planejado = sum(
        1 for refeicao in refeicoes_salvas
        if refeicao.receita_id
    )

    # Quantidade de refeições planejadas em cada semana.
    semanas = semanas.prefetch_related('refeicoes')

    for item in semanas:
        item.total_planejado = sum(
            1 for refeicao in item.refeicoes.all()
            if refeicao.receita_id
        )

    return render(request, 'cardapio/meu_cardapio.html', {
        'dias_cardapio': dias_cardapio,
        'receitas': receitas,
        'total_planejado': total_planejado,
        'semana_atual': semana_atual,
        'semanas': semanas,
    })


@login_required
@require_POST
def criar_semana(request):

    nome = request.POST.get('nome', '').strip()

    if not nome:
        nome = 'Novo cardápio'

    if len(nome) > 100:
        messages.error(request, 'O nome deve ter até 100 caracteres.')
        return redirect('cardapio:meu_cardapio')

    with transaction.atomic():
        CardapioSemana.objects.filter(
            usuario=request.user,
            ativa=True
        ).update(ativa=False)

        semana = CardapioSemana.objects.create(
            usuario=request.user,
            nome=nome,
            ativa=True
        )

    messages.success(request, 'Novo cardápio criado com sucesso.')

    return redirect(
        'cardapio:semana',
        semana_id=semana.id
    )


@login_required
@require_POST
def duplicar_semana(request, semana_id):

    semana_original = get_object_or_404(
        CardapioSemana,
        id=semana_id,
        usuario=request.user
    )

    nome = request.POST.get('nome', '').strip()

    if not nome:
        nome = f'{semana_original.nome} - Cópia'

    if len(nome) > 100:
        messages.error(request, 'O nome deve ter até 100 caracteres.')
        return redirect(
            'cardapio:semana',
            semana_id=semana_original.id
        )

    with transaction.atomic():

        CardapioSemana.objects.filter(
            usuario=request.user,
            ativa=True
        ).update(ativa=False)

        nova_semana = CardapioSemana.objects.create(
            usuario=request.user,
            nome=nome,
            ativa=True
        )

        refeicoes = RefeicaoCardapio.objects.filter(
            usuario=request.user,
            semana=semana_original
        )

        novas_refeicoes = [
            RefeicaoCardapio(
                usuario=request.user,
                semana=nova_semana,
                dia_semana=refeicao.dia_semana,
                tipo_refeicao=refeicao.tipo_refeicao,
                receita=refeicao.receita,
            )
            for refeicao in refeicoes
        ]

        RefeicaoCardapio.objects.bulk_create(novas_refeicoes)

    messages.success(request, 'Variação criada com sucesso.')

    return redirect(
        'cardapio:semana',
        semana_id=nova_semana.id
    )


@login_required
@require_POST
def renomear_semana(request, semana_id):

    semana = get_object_or_404(
        CardapioSemana,
        id=semana_id,
        usuario=request.user
    )

    nome = request.POST.get('nome', '').strip()

    if not nome:
        messages.error(request, 'Informe um nome para o cardápio.')

    elif len(nome) > 100:
        messages.error(request, 'O nome deve ter até 100 caracteres.')

    else:
        semana.nome = nome
        semana.save(update_fields=['nome', 'data_atualizacao'])
        messages.success(request, 'Cardápio renomeado com sucesso.')

    return redirect(
        'cardapio:semana',
        semana_id=semana.id
    )


@login_required
@require_POST
def excluir_semana(request, semana_id):

    semana = get_object_or_404(
        CardapioSemana,
        id=semana_id,
        usuario=request.user
    )

    if CardapioSemana.objects.filter(
        usuario=request.user
    ).count() <= 1:
        messages.error(
            request,
            'Você precisa manter pelo menos um cardápio.'
        )
        return redirect('cardapio:meu_cardapio')

    era_ativa = semana.ativa

    with transaction.atomic():
        semana.delete()

        if era_ativa:
            nova_ativa = CardapioSemana.objects.filter(
                usuario=request.user
            ).first()

            if nova_ativa:
                nova_ativa.ativa = True
                nova_ativa.save(update_fields=['ativa'])

    messages.success(request, 'Cardápio excluído com sucesso.')

    return redirect('cardapio:meu_cardapio')


@login_required
@require_POST
def salvar_refeicao(request, semana_id):

    semana = get_object_or_404(
        CardapioSemana,
        id=semana_id,
        usuario=request.user
    )

    try:
        dia = int(request.POST.get('dia'))
    except (TypeError, ValueError):
        return JsonResponse({
            'sucesso': False,
            'erro': 'Dia da semana inválido.',
        }, status=400)

    tipo = request.POST.get('tipo')
    receita_id = request.POST.get('receita_id', '').strip()

    dias_validos = dict(RefeicaoCardapio.DIAS_SEMANA)
    tipos_validos = dict(RefeicaoCardapio.TIPOS_REFEICAO)

    if dia not in dias_validos or tipo not in tipos_validos:
        return JsonResponse({
            'sucesso': False,
            'erro': 'Dia ou refeição inválidos.',
        }, status=400)

    if not receita_id:
        RefeicaoCardapio.objects.filter(
            usuario=request.user,
            semana=semana,
            dia_semana=dia,
            tipo_refeicao=tipo,
        ).delete()

        return JsonResponse({
            'sucesso': True,
            'removida': True,
        })

    receita = get_object_or_404(
        Receita,
        id=receita_id,
        status='publicada',
    )

    RefeicaoCardapio.objects.update_or_create(
        usuario=request.user,
        semana=semana,
        dia_semana=dia,
        tipo_refeicao=tipo,
        defaults={'receita': receita},
    )

    imagem_url = receita.imagem.url if receita.imagem else ''

    return JsonResponse({
        'sucesso': True,
        'removida': False,
        'receita': receita.nome,
        'imagem': imagem_url,
    })
