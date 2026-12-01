
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm, PasswordChangeForm


class CadastroForm(UserCreationForm):
    email = forms.EmailField(
        label='E-mail',
        required=True
    )

    class Meta:
        model = User
        fields = ('first_name', 'email', 'password1', 'password2')

        labels = {
            'first_name': 'Nome',
        }

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                'Este e-mail já está cadastrado.'
            )

        return email

    def save(self, commit=True):
        usuario = super().save(commit=False)
        usuario.username = self.cleaned_data['email'].strip().lower()
        usuario.email = self.cleaned_data['email'].strip().lower()

        if commit:
            usuario.save()

        return usuario


class LoginForm(AuthenticationForm):
    username = forms.EmailField(
        label='E-mail',
        widget=forms.EmailInput(attrs={
            'autofocus': True,
            'placeholder': 'seu@email.com',
        })
    )

    password = forms.CharField(
        label='Senha',
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Sua senha',
        })
    )


class PerfilForm(forms.ModelForm):
    email = forms.EmailField(label='E-mail')

    class Meta:
        model = User
        fields = ('first_name', 'email')
        labels = {
            'first_name': 'Nome',
        }
        widgets = {
            'first_name': forms.TextInput(attrs={
                'placeholder': 'Seu nome',
            }),
            'email': forms.EmailInput(attrs={
                'placeholder': 'seu@email.com',
            }),
        }

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()

        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('Este e-mail já está sendo utilizado.')

        return email

    def save(self, commit=True):
        usuario = super().save(commit=False)
        usuario.email = self.cleaned_data['email'].strip().lower()
        usuario.username = usuario.email

        if commit:
            usuario.save()

        return usuario


class CadastroForm(UserCreationForm):
    email = forms.EmailField(label='E-mail', required=True)

    class Meta:
        model = User
        fields = ('first_name', 'email', 'password1', 'password2')
        labels = {'first_name': 'Nome'}

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('Este e-mail já está cadastrado.')

        return email

    def save(self, commit=True):
        usuario = super().save(commit=False)
        usuario.username = self.cleaned_data['email'].strip().lower()
        usuario.email = self.cleaned_data['email'].strip().lower()

        if commit:
            usuario.save()

        return usuario


class LoginForm(AuthenticationForm):
    username = forms.EmailField(
        label='E-mail',
        widget=forms.EmailInput(attrs={
            'autofocus': True,
            'placeholder': 'seu@email.com',
        })
    )

    password = forms.CharField(
        label='Senha',
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Sua senha',
        })
    )