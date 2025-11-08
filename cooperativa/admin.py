from django.contrib import admin
from django.utils.html import format_html
from .models import Cooperado, AtividadeProfissional, Documentacao, Contribuicao
from .forms import CooperadoForm


@admin.register(Cooperado)
class CooperadoAdmin(admin.ModelAdmin):
    form = CooperadoForm
    fieldsets = (
        ('DADOS DE QUEM TE INDICOU', {
            'fields': (
                ('Nome_do_Indicador', 'Celular_Indicador', 'email_indicador'),
            ),
            'classes': ('wide',)
        }),
        ('DADOS PESSOAIS', {
            'fields': (
                ('Nome_do_Cooperado', 'RG', 'CPF_Cooperado', 'Nascimento'),
                ('Estado_Civil', 'Naturalidade', 'Nacionalidade'),
                ('Sexo', 'Escolaridade'),
                ('Nome_do_Pai', 'Nome_da_Mãe'),
                ('Nome_do_Conjuge', 'CPF_Conjuge'),
            ),
            'classes': ('wide',)
        }),
        ('DADOS DE CADASTRO', {
            'fields': (
                ('endereco', 'bairro'),
                ('complemento', 'CEP', 'cidade'),
                ('estado', 'Telefone_Residencial', 'Celular_Cooperado'),
                ('email_cooperado',),
            ),
            'classes': ('wide',)
        }),
        ('DADOS BANCÁRIOS E COMERCIAIS', {
            'fields': (
                ('Banco', 'Agencia', 'Conta_Corrente'),
                ('Empresa_Trabalho', 'Cargo'),
                ('CTPS_Serie', 'NIS_PIS', 'Matricula'),
            ),
            'classes': ('wide',)
        }),
        ('ATIVIDADES PROFISSIONAIS', {
            'fields': ('atividades',),
            'description': 'Marcar na relação abaixo qual(is) atividade(s) o Cooperado está apto a desenvolver',
            'classes': ('wide',)
        }),
        ('DOCUMENTAÇÃO', {
            'fields': ('documentacao',),
            'description': '(para uso da Cooperativa)',
            'classes': ('wide',)
        }),
        ('CADASTRO DO COOPERADO', {
            'fields': (
                ('Local_de_Cadastro', 'Capital_social'),
                ('data_admissao',),
                ('is_active', 'is_inadimplente'),
            ),
            'description': '(para uso da Cooperativa)',
            'classes': ('wide',)
        }),
    )
    
    list_display = ('Nome_do_Cooperado', 'CPF_Cooperado', 'email_cooperado', 'Celular_Cooperado', 'status_cooperado')
    list_filter = ('is_active', 'is_inadimplente')
    search_fields = ('Nome_do_Cooperado', 'CPF_Cooperado', 'email_cooperado', 'Celular_Cooperado')

    def status_cooperado(self, obj):
        if not obj.is_active:
            return format_html('<span style="color: red;">Inativo</span>')
        elif obj.is_inadimplente:
            return format_html('<span style="color: orange;">Inadimplente</span>')
        return format_html('<span style="color: green;">Ativo</span>')
    status_cooperado.short_description = 'Status'

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        form.base_fields['atividades'].queryset = AtividadeProfissional.objects.all()
        form.base_fields['documentacao'].queryset = Documentacao.objects.all()
        return form


@admin.register(Contribuicao)
class ContribuicaoAdmin(admin.ModelAdmin):
    list_display = ('cooperado', 'valor', 'data_vencimento', 'data_pagamento', 'status', 'registrado_por', 'criado_em')
    list_filter = ('status',)
    search_fields = ('cooperado__Nome_do_Cooperado', 'registrado_por')
    fieldsets = (
        ('Informações da Contribuição', {
            'fields': (
                'cooperado',
                ('valor', 'data_vencimento'),
                ('data_pagamento', 'status'),
                'comprovante',
                'observacoes',
                'registrado_por'
            )
        }),
    )


@admin.register(AtividadeProfissional)
class AtividadeProfissionalAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'nome')
    search_fields = ('codigo', 'nome')


@admin.register(Documentacao)
class DocumentacaoAdmin(admin.ModelAdmin):
    list_display = ('tipo',)
    list_filter = ('tipo',)