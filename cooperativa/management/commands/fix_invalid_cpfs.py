from django.core.management.base import BaseCommand
from django.db import transaction
from cooperativa.models import Cooperado


class Command(BaseCommand):
    help = 'Corrige cooperados com CPF inválido ("-", "", "N/A") atribuindo placeholders sequenciais de zeros.'

    def add_arguments(self, parser):
        parser.add_argument('--start', type=int, default=1, help='Número inicial para o sufixo sequencial')
        parser.add_argument('--preview', action='store_true', help='Mostrar o que seria alterado sem salvar as mudanças')

    def handle(self, *args, **options):
        start = options.get('start', 1)
        preview = options.get('preview', False)
        invalid_markers = ['', '-', '—', 'NA', 'N/A', None]

        qs = Cooperado.objects.filter(cpf__in=invalid_markers).order_by('id')
        total = qs.count()
        if total == 0:
            self.stdout.write('Nenhum cooperado com CPF inválido encontrado.')
            return

        if preview:
            self.stdout.write(f'Preview: encontrados {total} cooperados com CPF inválido. Não será feita nenhuma alteração.')
        else:
            self.stdout.write(f'Encontrados {total} cooperados com CPF inválido. Corrigindo...')

        counter = start
        # prepare a set of existing CPFs to ensure uniqueness without hitting DB repeatedly
        existing_cpfs = set(Cooperado.objects.exclude(cpf__in=invalid_markers).values_list('cpf', flat=True))
        assigned = set()

        if preview:
            for obj in qs:
                # generate placeholder of length 11: zero padded number
                while True:
                    placeholder = str(counter).rjust(11, '0')
                    if placeholder not in existing_cpfs and placeholder not in assigned:
                        break
                    counter += 1

                old = obj.cpf
                assigned.add(placeholder)
                self.stdout.write(f'[PREVIEW] ID {obj.id}: CPF "{old}" -> "{placeholder}"')
                counter += 1

            self.stdout.write(self.style.SUCCESS(f'Preview concluído. {total} CPFs seriam atualizados.'))
            return

        with transaction.atomic():
            for obj in qs:
                # generate placeholder of length 11: zero padded number
                while True:
                    placeholder = str(counter).rjust(11, '0')
                    # ensure uniqueness
                    if not Cooperado.objects.filter(cpf=placeholder).exists():
                        break
                    counter += 1

                old = obj.cpf
                obj.cpf = placeholder
                obj.save()
                self.stdout.write(f'ID {obj.id}: CPF "{old}" -> "{placeholder}"')
                counter += 1

        self.stdout.write(self.style.SUCCESS(f'Correção concluída. {total} CPFs atualizados.'))
