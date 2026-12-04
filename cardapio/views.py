
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404
from django.views.decorators.http import require_POST

from receitas.models import Receita
from .models import RefeicaoCardapio


@login_required
def meu_cardapio(request):
    tipos = RefeicaoCardapio.TIPOS_REFEICAO
    dias = RefeicaoCardapio.DIAS_SEMANA

    refeicoes_salvas = RefeicaoCardapio.objects.filter(
        usuario=request.user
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

    return render(request, 'cardapio/meu_cardapio.html', {
        'dias_cardapio': dias_cardapio,
        'receitas': receitas,
        'total_planejado': total_planejado,
    })


@login_required
@require_POST
def salvar_refeicao(request):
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
