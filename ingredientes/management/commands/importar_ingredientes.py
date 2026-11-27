
import csv

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from ingredientes.models import Ingrediente


class Command(BaseCommand):
    help = 'Importa ingredientes de um arquivo CSV'

    def add_arguments(self, parser):
        parser.add_argument(
            'arquivo',
            type=str,
            help='Caminho do arquivo CSV'
        )

    @transaction.atomic
    def handle(self, *args, **options):
        caminho = options['arquivo']

        try:
            with open(caminho, 'r', encoding='utf-8-sig', newline='') as arquivo:
                leitor = csv.DictReader(arquivo)

                campos = {'nome', 'categoria', 'unidade_sugerida'}

                if not leitor.fieldnames or not campos.issubset(leitor.fieldnames):
                    raise CommandError(
                        'O CSV precisa ter as colunas: '
                        'nome, categoria e unidade_sugerida.'
                    )

                criados = 0
                atualizados = 0
                ignorados = 0

                for linha in leitor:
                    nome = (linha.get('nome') or '').strip()

                    if not nome:
                        ignorados += 1
                        continue

                    categoria = (linha.get('categoria') or '').strip()
                    unidade = (linha.get('unidade_sugerida') or '').strip()

                    ingrediente, criado = Ingrediente.objects.update_or_create(
                        nome__iexact=nome,
                        defaults={
                            'nome': nome,
                            'categoria': categoria,
                            'unidade_sugerida': unidade,
                        }
                    )

                    if criado:
                        criados += 1
                    else:
                        atualizados += 1

        except FileNotFoundError:
            raise CommandError(f'Arquivo não encontrado: {caminho}')

        self.stdout.write(
            self.style.SUCCESS(
                f'Importação concluída!\n'
                f'Criados: {criados}\n'
                f'Atualizados: {atualizados}\n'
                f'Ignorados: {ignorados}'
            )
        )
