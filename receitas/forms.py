
from django import forms
from django.utils.text import slugify

from .models import Receita


class ReceitaEnvioForm(forms.ModelForm):

    class Meta:
        model = Receita

        fields = [
            'nome',
            'descricao',
            'categoria',
            'imagem',
            'video_url',
            'tempo_preparo',
            'rendimento',
            'ingredientes_texto',
            'modo_preparo',
            'referencias',
        ]

        widgets = {
            'nome': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex.: Bolo de cenoura',
            }),
            'descricao': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Conte um pouco sobre sua receita...',
            }),
            'categoria': forms.Select(attrs={
                'class': 'form-select',
            }),
            'imagem': forms.ClearableFileInput(attrs={
                'class': 'form-control',
            }),
            'video_url': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://youtube.com/...',
            }),
            'tempo_preparo': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1,
            }),
            'rendimento': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1,
            }),
            'ingredientes_texto': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 8,
                'placeholder': 'Escreva os ingredientes, colocando cada um em uma linha...',
            }),
            'modo_preparo': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 8,
                'placeholder': 'Descreva o passo a passo...',
            }),
            'referencias': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Uma referência por linha (opcional)',
            }),
        }

    def save(self, commit=True):
        receita = super().save(commit=False)

        slug_base = slugify(receita.nome)[:200] or 'receita'
        slug = slug_base
        contador = 1

        while Receita.objects.filter(slug=slug).exclude(pk=receita.pk).exists():
            sufixo = f'-{contador}'
            slug = f'{slug_base[:220 - len(sufixo)]}{sufixo}'
            contador += 1

        receita.slug = slug

        if commit:
            receita.save()

        return receita
