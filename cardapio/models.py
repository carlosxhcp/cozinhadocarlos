
from django.conf import settings
from django.db import models


class CardapioSemana(models.Model):
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='cardapios_semanais'
    )

    nome = models.CharField(
        max_length=100,
        default='Meu cardápio'
    )

    ativa = models.BooleanField(default=False)

    data_criacao = models.DateTimeField(auto_now_add=True)
    data_atualizacao = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Cardápio semanal'
        verbose_name_plural = 'Cardápios semanais'
        ordering = ['-ativa', '-data_atualizacao', '-data_criacao']

    def __str__(self):
        return f'{self.nome} - {self.usuario}'


class RefeicaoCardapio(models.Model):

    DIAS_SEMANA = [
        (0, 'Segunda-feira'),
        (1, 'Terça-feira'),
        (2, 'Quarta-feira'),
        (3, 'Quinta-feira'),
        (4, 'Sexta-feira'),
        (5, 'Sábado'),
        (6, 'Domingo'),
    ]

    TIPOS_REFEICAO = [
        ('cafe_manha', 'Café da manhã'),
        ('almoco', 'Almoço'),
        ('cafe_tarde', 'Café da tarde'),
        ('jantar', 'Jantar'),
    ]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='refeicoes_cardapio'
    )

    # Nullable para preservar os planejamentos antigos
    # durante a atualização do banco de dados.
    semana = models.ForeignKey(
        CardapioSemana,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='refeicoes'
    )

    dia_semana = models.PositiveSmallIntegerField(
        choices=DIAS_SEMANA,
        verbose_name='Dia da semana'
    )

    tipo_refeicao = models.CharField(
        max_length=20,
        choices=TIPOS_REFEICAO,
        verbose_name='Refeição'
    )

    receita = models.ForeignKey(
        'receitas.Receita',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='planejamentos_cardapio',
        verbose_name='Receita'
    )

    data_atualizacao = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Refeição do cardápio'
        verbose_name_plural = 'Refeições do cardápio'
        ordering = ['dia_semana', 'tipo_refeicao']

        constraints = [
            models.UniqueConstraint(
                fields=[
                    'usuario',
                    'semana',
                    'dia_semana',
                    'tipo_refeicao',
                ],
                name='refeicao_unica_por_semana'
            )
        ]

    def __str__(self):
        return (
            f'{self.usuario} - '
            f'{self.get_dia_semana_display()} - '
            f'{self.get_tipo_refeicao_display()}'
        )
