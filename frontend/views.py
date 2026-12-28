
import hashlib
import random
import re

import nh3


from django.utils.html import linebreaks
from django_ratelimit.decorators import ratelimit
from django.contrib import messages
from django.contrib.auth.decorators import login_not_required, login_required
from django.db import transaction
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.template.loader import render_to_string

from receitas.models import Receita
from categorias.models import Categoria

from receitas.forms import (
    ReceitaEnvioForm,
)

def home(request):
    categorias = Categoria.objects.all()

    receitas = (
        Receita.objects
        .filter(status='publicada')
        .select_related('categoria')
        .order_by('-data_criacao')[:12]
    )

    return render(request, 'frontend/home.html', {
        'categorias': categorias,
        'receitas': receitas,
    })


def lista_receitas(request):
    termo = request.GET.get('q', '').strip()
    categoria_id = request.GET.get('categoria', '').strip()
    ordem = request.GET.get('ordem', 'aleatoria').strip()

    ordens_validas = ['aleatoria', 'recentes', 'alfabetica']
    if ordem not in ordens_validas:
        ordem = 'aleatoria'

    receitas = (
        Receita.objects
        .filter(status='publicada')
        .select_related('categoria')
    )

    if termo:
        receitas = receitas.filter(
            Q(nome__icontains=termo) |
            Q(descricao__icontains=termo) |
            Q(categoria__nome__icontains=termo) |
            Q(ingredientes_texto__icontains=termo)
        )

    if categoria_id:
        receitas = receitas.filter(categoria_id=categoria_id)

    receitas = receitas.distinct()

    if ordem == 'recentes':
        receitas = receitas.order_by('-data_criacao')

    elif ordem == 'alfabetica':
        receitas = receitas.order_by('nome')

    
    else:
        # Obtém os IDs das receitas disponíveis.
        ids = list(receitas.values_list('id', flat=True))

        # Identifica a combinação de busca e categoria.
        identificador = f'{termo}|{categoria_id}'

        hash_filtro = hashlib.md5(
            identificador.encode('utf-8')
        ).hexdigest()

        chave_sessao = f'receitas_aleatorias_{hash_filtro}'

        # Recupera a ordem salva na sessão.
        ids_salvos = request.session.get(chave_sessao)

        # Verifica se a lista salva é válida.
        if (
            not isinstance(ids_salvos, list)
            or len(ids_salvos) != len(ids)
            or set(ids_salvos) != set(ids)
        ):
            random.shuffle(ids)
            ids_salvos = ids

            request.session[chave_sessao] = ids_salvos

        # Monta as receitas na ordem aleatória.
        receitas_por_id = receitas.in_bulk(ids_salvos)

        receitas = [
            receitas_por_id[receita_id]
            for receita_id in ids_salvos
            if receita_id in receitas_por_id
        ]


    paginator = Paginator(receitas, 12)
    pagina = paginator.get_page(request.GET.get('page'))

    categorias = Categoria.objects.all().order_by('nome')

    return render(request, 'frontend/lista_receitas.html', {
    'receitas': pagina.object_list,
    'pagina': pagina,
    'categorias': categorias,
    'termo': termo,
    'categoria_selecionada': categoria_id,
    'ordem': ordem,
})


def buscar_receitas(request):
    termo = request.GET.get('q', '').strip()

    # Aceita ingredientes enviados como texto livre.
    ingredientes = request.GET.getlist('ingredientes')

    if len(ingredientes) == 1:
        ingredientes = [
            item.strip()
            for item in re.split(r'[,\n;]+', ingredientes[0])
            if item.strip()
        ]

    receitas = (
        Receita.objects
        .filter(status='publicada')
        .select_related('categoria')
    )

    if termo:
        receitas = receitas.filter(
            Q(nome__icontains=termo) |
            Q(descricao__icontains=termo) |
            Q(categoria__nome__icontains=termo)
        )

    # Todos os termos informados precisam existir na receita.
    for ingrediente in ingredientes:
        receitas = receitas.filter(
            ingredientes_texto__icontains=ingrediente
        )

    receitas = receitas.order_by('-data_criacao')

    return render(
        request,
        'frontend/partials/cards_receitas.html',
        {'receitas': receitas}
    )



def detalhe_receita(request, slug):
    receita = get_object_or_404(
        Receita.objects
        .filter(status='publicada')
        .select_related('categoria'),
        slug=slug
    )

    # Converte as quebras de linha em parágrafos e <br>
    # mantendo o texto original seguro contra HTML injetado.
    modo_preparo_formatado = linebreaks(
        receita.modo_preparo or ''
    )

    # Sanitiza o HTML gerado.
    modo_preparo_html = nh3.clean(
        modo_preparo_formatado,
        tags={
            'p', 'br',
            'strong', 'b',
            'em', 'i',
            'u',
            'ul', 'ol', 'li',
            'h2', 'h3',
            'a',
        },
        attributes={
            'a': {'href', 'title'},
        },
        url_schemes={'http', 'https', 'mailto'},
    )

    ingredientes = [
        linha.strip()
        for linha in receita.ingredientes_texto.splitlines()
        if linha.strip()
    ]

    return render(request, 'frontend/receita.html', {
        'receita': receita,
        'ingredientes': ingredientes,
        'modo_preparo_html': modo_preparo_html,
    })

@login_required
@ratelimit(key='user', rate='3/h', method='POST', block=True)
@ratelimit(key='ip', rate='5/h', method='POST', block=True)
@ratelimit(key='user', rate='10/d', method='POST', block=True)
def enviar_receita(request):
    receita = Receita()

    if request.method == 'POST':
        form = ReceitaEnvioForm(
            request.POST,
            request.FILES,
            instance=receita
        )

        if form.is_valid():
            receita = form.save(commit=False)

            receita.autor = request.user
            receita.status = 'pendente'
            receita.aprovada_por = None
            receita.data_aprovacao = None
            receita.motivo_rejeicao = ''

            receita.save()

            messages.success(
                request,
                'Sua receita foi enviada e está aguardando aprovação!'
            )

            return redirect('minhas_receitas')

    else:
        form = ReceitaEnvioForm(instance=receita)

    return render(
        request,
        'frontend/enviar_receita.html',
        {'form': form}
    )


@login_required
def minhas_receitas(request):

    receitas = (
        Receita.objects
        .filter(autor=request.user)
        .select_related('categoria')
        .order_by('-data_criacao')
    )

    return render(request, 'frontend/minhas_receitas.html', {
        'receitas': receitas,
    })