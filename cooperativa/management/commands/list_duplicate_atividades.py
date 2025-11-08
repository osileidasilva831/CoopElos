from django.core.management.base import BaseCommand
from django.db.models import Count
from cooperativa.models import AtividadeProfissional


class Command(BaseCommand):
    help = 'Lista atividades profissionais com nomes duplicados (mesmo nome, múltiplos registros)'

    def handle(self, *args, **options):
        qs = AtividadeProfissional.objects.values('nome').annotate(cnt=Count('id')).filter(cnt__gt=1)
        if not qs:
            self.stdout.write('Nenhuma atividade duplicada encontrada.')
            return
        self.stdout.write('Atividades duplicadas (nome -> [ids]):')
        for row in qs:
            nome = row['nome']
            objs = AtividadeProfissional.objects.filter(nome=nome).order_by('id')
            ids = [str(o.id) for o in objs]
            self.stdout.write(f"- {nome} -> {', '.join(ids)}")
