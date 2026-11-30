import re
from django.db import models

class Receita(models.Model):

    STATUS_CHOICES = [
        ('rascunho', 'Rascunho'),
        ('publicada', 'Publicada'),
    ]

    nome = models.CharField(max_length=200, verbose_name='Nome')
    slug = models.SlugField(max_length=220, unique=True, verbose_name='Identificador')
    descricao = models.TextField(verbose_name='Descrição')

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='publicada',
        verbose_name='Status'
    )

    referencias = models.TextField(
        "Referências",
        blank=True,
        help_text="Uma referência por linha. Ex.: livros, sites, autores.",
    )

    categoria = models.ForeignKey(
        'categorias.Categoria',
        on_delete=models.PROTECT,
        related_name='receitas',
        verbose_name='Categoria'
    )

    imagem = models.ImageField(
        upload_to='receitas/',
        blank=True,
        null=True,
        verbose_name='Imagem'
    )
    video_url = models.URLField(
        "Link do vídeo",
        blank=True,
        help_text="Cole o link normal do YouTube ou Vimeo.",
    )

    @property
    def video_embed_url(self):
        """Converte links normais em URL de embed."""
        url = (self.video_url or "").strip()
        if not url:
            return ""

        # YouTube: watch?v=ID, youtu.be/ID, shorts/ID, embed/ID
        yt = re.search(
            r"(?:youtube\.com/(?:watch\?v=|shorts/|embed/)|youtu\.be/)([\w-]{11})",
            url,
        )
        if yt:
            return f"https://www.youtube.com/embed/{yt.group(1)}?rel=0"

        # Vimeo: vimeo.com/ID
        vm = re.search(r"vimeo\.com/(?:video/)?(\d+)", url)
        if vm:
            return f"https://player.vimeo.com/video/{vm.group(1)}"

        return ""

    ingredientes = models.ManyToManyField(
        'ingredientes.Ingrediente',
        through='ReceitaIngrediente',
        related_name='receitas',
        verbose_name='Ingredientes'
    )

    modo_preparo = models.TextField(verbose_name='Modo de preparo')
    tempo_preparo = models.PositiveIntegerField(
        verbose_name='Tempo de preparo (minutos)'
    )
    rendimento = models.PositiveIntegerField(verbose_name='Rendimento')

    data_criacao = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Data de criação'
    )

    data_atualizacao = models.DateTimeField(
        auto_now=True,
        verbose_name='Última atualização'
    )

    

    class Meta:
        verbose_name = 'Receita'
        verbose_name_plural = 'Receitas'
        ordering = ['-data_criacao']

    def __str__(self):
        return self.nome



class ReceitaIngrediente(models.Model):

    receita = models.ForeignKey(
        Receita,
        on_delete=models.CASCADE,
        related_name='ingredientes_utilizados'
    )

    ingrediente = models.ForeignKey(
        'ingredientes.Ingrediente',
        on_delete=models.PROTECT,
        related_name='utilizacoes'
    )

    quantidade = models.CharField(
        max_length=100,
        verbose_name='Quantidade'
    )

    class Meta:
        verbose_name = 'Ingrediente da receita'
        verbose_name_plural = 'Ingredientes das receitas'

        constraints = [
            models.UniqueConstraint(
                fields=['receita', 'ingrediente'],
                name='ingrediente_unico_por_receita'
            )
        ]

    def __str__(self):
        return f'{self.ingrediente} - {self.quantidade}'