
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import user_passes_test
from django.utils.text import slugify
from django.db.models import Q, ProtectedError
from django.contrib import messages
from django.utils import timezone
from django.views.decorators.http import require_POST

from receitas.models import Receita
from categorias.models import Categoria

from .forms import (
    ReceitaForm,
    CategoriaForm,
)


# Permite acesso somente a usuários administradores.
admin_required = user_passes_test(
    lambda user: user.is_authenticated and user.is_staff,
    login_url='painel:login'
)


@admin_required
def dashboard(request):
    contexto = {
        'total_receitas': Receita.objects.count(),
        'total_categorias': Categoria.objects.count(),

        'receitas_recentes': Receita.objects.select_related(
            'categoria'
        ).order_by('-data_criacao')[:5],
    }

    return render(request, 'painel/dashboard.html', contexto)


@admin_required
def lista_receitas(request):
    busca = request.GET.get('q', '').strip()

    receitas = Receita.objects.select_related('categoria').all()

    if busca:
        receitas = receitas.filter(
            Q(nome__icontains=busca) |
            Q(categoria__nome__icontains=busca) |
            Q(ingredientes_texto__icontains=busca)
        )

    contexto = {
        'receitas': receitas,
        'busca': busca,
    }

    return render(request, 'painel/receitas/lista.html', contexto)


@admin_required
def lista_rascunhos(request):
    busca = request.GET.get('q', '').strip()

    receitas = Receita.objects.filter(
        status='rascunho'
    ).select_related('categoria')

    if busca:
        receitas = receitas.filter(
            Q(nome__icontains=busca) |
            Q(categoria__nome__icontains=busca) |
            Q(ingredientes_texto__icontains=busca)
        )

    return render(request, 'painel/receitas/rascunhos.html', {
        'receitas': receitas,
        'busca': busca,
    })


@admin_required
def criar_receita(request):
    if request.method == 'POST':
        form = ReceitaForm(request.POST, request.FILES)

        if form.is_valid():
            receita = form.save(commit=False)

            # Define o status conforme o botão pressionado.
            status = request.POST.get('status', 'rascunho')

            if status not in ['rascunho', 'publicada']:
                status = 'rascunho'

            receita.status = status

            if not receita.slug:
                receita.slug = slugify(receita.nome)

            receita.save()

            messages.success(
                request,
                'Receita salva com sucesso!'
            )

            return redirect('painel:lista_receitas')

    else:
        form = ReceitaForm()

    return render(request, 'painel/receitas/formulario.html', {
        'form': form,
        'receita': None,
    })


@admin_required
def editar_receita(request, pk):
    receita = get_object_or_404(Receita, pk=pk)

    if request.method == 'POST':
        form = ReceitaForm(
            request.POST,
            request.FILES,
            instance=receita
        )

        if form.is_valid():
            receita = form.save(commit=False)

            # Define o status conforme o botão pressionado.
            status = request.POST.get('status', receita.status)

            if status not in ['rascunho', 'publicada']:
                status = receita.status

            receita.status = status

            if not receita.slug:
                receita.slug = slugify(receita.nome)

            receita.save()

            messages.success(
                request,
                'Receita atualizada com sucesso!'
            )

            return redirect('painel:lista_receitas')

    else:
        form = ReceitaForm(instance=receita)

    return render(request, 'painel/receitas/formulario.html', {
        'form': form,
        'receita': receita,
    })


@admin_required
def excluir_receita(request, pk):
    receita = get_object_or_404(Receita, pk=pk)

    if request.method == 'POST':
        receita.delete()

        messages.success(
            request,
            'Receita excluída com sucesso!'
        )

        return redirect('painel:lista_receitas')

    return render(request, 'painel/receitas/excluir.html', {
        'receita': receita,
    })


@admin_required
def lista_categorias(request):
    categorias = Categoria.objects.all()

    return render(request, 'painel/categorias/lista.html', {
        'categorias': categorias,
    })


@admin_required
def criar_categoria(request):
    if request.method == 'POST':
        form = CategoriaForm(request.POST, request.FILES)

        if form.is_valid():
            categoria = form.save(commit=False)

            if not categoria.slug:
                categoria.slug = slugify(categoria.nome)

            categoria.save()

            messages.success(
                request,
                'Categoria cadastrada com sucesso!'
            )

            return redirect('painel:lista_categorias')

    else:
        form = CategoriaForm()

    return render(request, 'painel/categorias/formulario.html', {
        'form': form,
        'titulo': 'Nova categoria',
    })


@admin_required
def editar_categoria(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk)

    if request.method == 'POST':
        form = CategoriaForm(
            request.POST,
            request.FILES,
            instance=categoria
        )

        if form.is_valid():
            categoria = form.save(commit=False)

            if not categoria.slug:
                categoria.slug = slugify(categoria.nome)

            categoria.save()

            messages.success(
                request,
                'Categoria atualizada com sucesso!'
            )

            return redirect('painel:lista_categorias')

    else:
        form = CategoriaForm(instance=categoria)

    return render(request, 'painel/categorias/formulario.html', {
        'form': form,
        'titulo': 'Editar categoria',
        'categoria': categoria,
    })


@admin_required
def excluir_categoria(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk)

    if request.method == 'POST':
        try:
            categoria.delete()

            messages.success(
                request,
                'Categoria excluída com sucesso!'
            )

        except ProtectedError:
            messages.error(
                request,
                'Não é possível excluir esta categoria porque existem receitas vinculadas a ela.'
            )

        return redirect('painel:lista_categorias')

    return render(request, 'painel/categorias/excluir.html', {
        'categoria': categoria,
    })


@admin_required
def receitas_pendentes(request):
    receitas = (
        Receita.objects
        .filter(status='pendente')
        .select_related('categoria', 'autor')
        .order_by('data_criacao')
    )

    return render(request, 'painel/receitas/pendentes.html', {
        'receitas': receitas,
    })


@admin_required
def analisar_receita(request, pk):
    receita = get_object_or_404(
        Receita.objects.select_related('categoria', 'autor'),
        pk=pk,
        status='pendente'
    )

    return render(request, 'painel/receitas/analisar.html', {
        'receita': receita,
    })


@admin_required
@require_POST
def aprovar_receita(request, pk):
    receita = get_object_or_404(
        Receita,
        pk=pk,
        status='pendente'
    )

    receita.status = 'publicada'
    receita.aprovada_por = request.user
    receita.data_aprovacao = timezone.now()
    receita.motivo_rejeicao = ''
    receita.save()

    messages.success(
        request,
        f'A receita "{receita.nome}" foi aprovada e publicada!'
    )

    return redirect('painel:receitas_pendentes')


@admin_required
@require_POST
def rejeitar_receita(request, pk):
    receita = get_object_or_404(
        Receita,
        pk=pk,
        status='pendente'
    )

    motivo = request.POST.get('motivo_rejeicao', '').strip()

    if not motivo:
        messages.error(
            request,
            'Informe o motivo da rejeição.'
        )

        return redirect('painel:analisar_receita', pk=pk)

    receita.status = 'rejeitada'
    receita.aprovada_por = None
    receita.data_aprovacao = None
    receita.motivo_rejeicao = motivo
    receita.save()

    messages.success(
        request,
        f'A receita "{receita.nome}" foi rejeitada.'
    )

    return redirect('painel:receitas_pendentes')
