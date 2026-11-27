
import re
import unicodedata

from decimal import Decimal, InvalidOperation

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from ingredientes.models import Ingrediente
from .models import ListaCompras, ItemLista


def resposta_ajax(request):
    return request.headers.get('x-requested-with') == 'XMLHttpRequest'


def normalizar_texto(texto):
    texto = unicodedata.normalize('NFKD', str(texto or '')).casefold()

    return ''.join(
        caractere
        for caractere in texto
        if not unicodedata.combining(caractere)
    )


def converter_preco(valor):
    """
    Converte o preço informado para Decimal.
    Aceita:
    10
    10.50
    10,50
    Vazio -> None
    """

    valor = str(valor or '').strip().replace(',', '.')

    if not valor:
        return None

    try:
        preco = Decimal(valor)

        if not preco.is_finite() or preco < 0:
            raise InvalidOperation

        return preco.quantize(Decimal('0.01'))

    except (InvalidOperation, ValueError):
        raise ValueError('Informe um preço válido.')


def multiplicador_quantidade(quantidade):
    """
    Extrai o número inicial da quantidade.
    Exemplos:
    2 kg -> 2
    2,5 kg -> 2.5
    3 unidades -> 3
    vazio -> 1
    """

    quantidade = str(quantidade or '').strip()

    if not quantidade:
        return Decimal('1')

    resultado = re.match(
        r'^\s*(\d+(?:[.,]\d+)?)',
        quantidade
    )

    if not resultado:
        return Decimal('1')

    try:
        valor = Decimal(
            resultado.group(1).replace(',', '.')
        )

        return valor if valor > 0 else Decimal('1')

    except InvalidOperation:
        return Decimal('1')


def calcular_total(lista):
    total = Decimal('0.00')

    for item in lista.itens.all():
        if item.preco is None:
            continue

        quantidade = multiplicador_quantidade(item.quantidade)

        total += item.preco * quantidade

    return total.quantize(Decimal('0.01'))


@login_required
def minha_lista(request):

    lista, criada = ListaCompras.objects.get_or_create(
        usuario=request.user,
        defaults={'nome': 'Minha lista'}
    )

    itens = lista.itens.all()

    total_itens = itens.count()
    itens_comprados = itens.filter(comprado=True).count()

    grupos_dict = {}

    for item in itens:
        categoria = item.categoria or 'Outros'

        if categoria not in grupos_dict:
            grupos_dict[categoria] = []

        grupos_dict[categoria].append(item)

    grupos = [
        {'nome': categoria, 'itens': produtos}
        for categoria, produtos in sorted(grupos_dict.items())
    ]

    contexto = {
        'lista': lista,
        'itens': itens,
        'grupos': grupos,
        'total_itens': total_itens,
        'itens_comprados': itens_comprados,
        'total_estimado': calcular_total(lista),
    }

    return render(
        request,
        'lista_compras/minha_lista.html',
        contexto
    )


@login_required
@require_POST
def adicionar_item(request):

    lista = get_object_or_404(
        ListaCompras,
        usuario=request.user
    )

    nome = request.POST.get('nome', '').strip()
    quantidade = request.POST.get('quantidade', '').strip()

    try:
        preco = converter_preco(
            request.POST.get('preco', '')
        )

    except ValueError as erro:

        if resposta_ajax(request):
            return JsonResponse({
                'sucesso': False,
                'erro': str(erro)
            }, status=400)

        return redirect('lista_compras:minha_lista')

    if not nome:
        if resposta_ajax(request):
            return JsonResponse(
                {
                    'sucesso': False,
                    'erro': 'Informe o nome do produto.'
                },
                status=400
            )

        return redirect('lista_compras:minha_lista')

    ingrediente = Ingrediente.objects.filter(
        nome__iexact=nome
    ).first()

    categoria = (
        ingrediente.categoria.strip()
        if ingrediente and ingrediente.categoria and ingrediente.categoria.strip()
        else 'Outros'
    )

    item = ItemLista.objects.create(
        lista=lista,
        nome=nome,
        categoria=categoria,
        quantidade=quantidade,
        preco=preco
    )

    if resposta_ajax(request):

        return JsonResponse({
            'sucesso': True,
            'item': {
                'id': item.id,
                'nome': item.nome,
                'quantidade': item.quantidade,
                'categoria': item.categoria,
                'comprado': item.comprado,
                'preco': str(item.preco) if item.preco is not None else '',
            },
            'total_itens': lista.itens.count(),
            'itens_comprados': lista.itens.filter(comprado=True).count(),
            'total_estimado': str(calcular_total(lista)),
        })

    return redirect('lista_compras:minha_lista')


@login_required
@require_POST
def alternar_item(request, item_id):

    item = get_object_or_404(
        ItemLista,
        id=item_id,
        lista__usuario=request.user
    )

    item.comprado = not item.comprado
    item.save(update_fields=['comprado'])

    if resposta_ajax(request):

        lista = item.lista

        return JsonResponse({
            'sucesso': True,
            'id': item.id,
            'comprado': item.comprado,
            'total_itens': lista.itens.count(),
            'itens_comprados': lista.itens.filter(comprado=True).count(),
            'total_estimado': str(calcular_total(lista)),
        })

    return redirect('lista_compras:minha_lista')


@login_required
@require_POST
def excluir_item(request, item_id):

    item = get_object_or_404(
        ItemLista,
        id=item_id,
        lista__usuario=request.user
    )

    lista = item.lista
    item.delete()

    if resposta_ajax(request):

        return JsonResponse({
            'sucesso': True,
            'id': item_id,
            'total_itens': lista.itens.count(),
            'itens_comprados': lista.itens.filter(comprado=True).count(),
            'total_estimado': str(calcular_total(lista)),
        })

    return redirect('lista_compras:minha_lista')


@login_required
@require_POST
def limpar_comprados(request):

    lista = get_object_or_404(
        ListaCompras,
        usuario=request.user
    )

    lista.itens.filter(comprado=True).delete()

    if resposta_ajax(request):

        return JsonResponse({
            'sucesso': True,
            'total_itens': lista.itens.count(),
            'itens_comprados': 0,
            'total_estimado': str(calcular_total(lista)),
        })

    return redirect('lista_compras:minha_lista')


@login_required
@require_POST
def alternar_precos(request):

    lista = get_object_or_404(
        ListaCompras,
        usuario=request.user
    )

    lista.mostrar_precos = request.POST.get('ativado') == 'true'
    lista.save(update_fields=['mostrar_precos'])

    return JsonResponse({
        'sucesso': True,
        'mostrar_precos': lista.mostrar_precos,
        'total_estimado': str(calcular_total(lista)),
    })


@login_required
@require_POST
def atualizar_preco(request, item_id):

    item = get_object_or_404(
        ItemLista,
        id=item_id,
        lista__usuario=request.user
    )

    try:
        item.preco = converter_preco(
            request.POST.get('preco', '')
        )

    except ValueError as erro:
        return JsonResponse({
            'sucesso': False,
            'erro': str(erro)
        }, status=400)

    item.save(update_fields=['preco'])

    return JsonResponse({
        'sucesso': True,
        'preco': str(item.preco) if item.preco is not None else '',
        'total_estimado': str(calcular_total(item.lista)),
    })


@login_required
def sugerir_ingredientes(request):

    termo = request.GET.get('q', '').strip()
    resultados = []

    if len(termo) >= 2:

        termo_normalizado = normalizar_texto(termo)

        ingredientes = Ingrediente.objects.only(
            'id',
            'nome',
            'categoria',
            'unidade_sugerida'
        ).order_by('nome')

        for ingrediente in ingredientes:

            if termo_normalizado in normalizar_texto(ingrediente.nome):

                resultados.append({
                    'id': ingrediente.id,
                    'nome': ingrediente.nome,
                    'categoria': ingrediente.categoria or 'Outros',
                    'unidade_sugerida': ingrediente.unidade_sugerida or '',
                })

                if len(resultados) >= 10:
                    break

    return JsonResponse({
        'ingredientes': resultados
    })
