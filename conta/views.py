from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.views import LoginView
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.urls import reverse

from .forms import CadastroForm, LoginForm, PerfilForm
from django.contrib.auth.forms import PasswordChangeForm


def cadastro(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = CadastroForm(request.POST)

        if form.is_valid():
            usuario = form.save()
            login(request, usuario)
            messages.success(request, 'Sua conta foi criada com sucesso!')
            return redirect('lista_compras:minha_lista')
    else:
        form = CadastroForm()

    return render(request, 'conta/cadastro.html', {'form': form})


class ContaLoginView(LoginView):
    template_name = 'conta/login.html'
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def get_success_url(self):
        return self.get_redirect_url() or reverse('conta:perfil')


@login_required
def perfil(request):
    usuario = request.user

    perfil_form = PerfilForm(instance=usuario)
    senha_form = PasswordChangeForm(user=usuario)

    if request.method == 'POST':
        acao = request.POST.get('acao')

        if acao == 'atualizar_perfil':
            perfil_form = PerfilForm(request.POST, instance=usuario)

            if perfil_form.is_valid():
                perfil_form.save()
                messages.success(request, 'Seus dados foram atualizados!')
                return redirect('conta:perfil')

        elif acao == 'alterar_senha':
            senha_form = PasswordChangeForm(usuario, request.POST)

            if senha_form.is_valid():
                senha_form.save()
                update_session_auth_hash(request, usuario)
                messages.success(request, 'Sua senha foi alterada com sucesso!')
                return redirect('conta:perfil')

    return render(request, 'conta/perfil.html', {
        'perfil_form': perfil_form,
        'senha_form': senha_form,
    })


@login_required
def sair(request):
    if request.method == 'POST':
        logout(request)

    return redirect('home')