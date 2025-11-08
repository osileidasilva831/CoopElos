from django.db import models
from phonenumber_field.modelfields import PhoneNumberField



from django.db import models
from phonenumber_field.modelfields import PhoneNumberField



# Modelo para atividades profissionais (permite múltiplas opções marcadas)
class AtividadeProfissional(models.Model):
    codigo = models.CharField(max_length=30, unique=True)
    nome = models.CharField(max_length=200)

    def __str__(self):
        return self.nome


# Modelo para documentação enviada
class Documentacao(models.Model):
    tipo = models.CharField(
        max_length=30,
        choices=[
            ('CARTEIRA_CONSELHO', 'Carteira de registro no Conselho Profissional'),
            ('CERTIFICADOS', 'Atestados técnicos, certificados de cursos, palestras, etc.'),
            ('CURRICULO', 'Currículo profissional adaptado ao padrão Engecoop'),
            ('DESCRICAO_ESPECIALIDADES', 'Descrição sucinta de especialidade(s)'),
            ('OUTROS', 'Outros'),
        ],
    )
    arquivo = models.FileField(upload_to='documentos/', blank=True, null=True)

    def __str__(self):
        return self.get_tipo_display()


class Cooperado(models.Model):
    # Dados de indicação
    Nome_do_Indicador = models.CharField(max_length=200, blank=True, default='N/A', db_index=True)
    Celular_Indicador = PhoneNumberField(blank=True, region="BR", default='N/A')
    email_indicador = models.CharField(max_length=200, blank=True, default='N/A', verbose_name='e-mail indicador')

    class Meta:
        indexes = [
            models.Index(fields=['CPF_Cooperado']),
            models.Index(fields=['Nome_do_Cooperado']),
            models.Index(fields=['email_cooperado']),
        ]

    # Dados pessoais
    Nome_do_Cooperado = models.CharField(max_length=200)
    RG = models.CharField(max_length=20, blank=True)
    CPF_Cooperado = models.CharField(max_length=14, unique=True)
    Nascimento = models.DateField(blank=True, null=True)

    ESTADO_CIVIL_CHOICES = [
        ('CASADO', 'Casado(a)'),
        ('SOLTEIRO', 'Solteiro(a)'),
        ('VIUVO', 'Viúvo(a)'),
        ('OUTRO', 'Outro'),
    ]

    SEXO_CHOICES = [
        ('M', 'Masculino'),
        ('F', 'Feminino'),
        ('O', 'Outro'),
    ]

    ESCOLARIDADE_CHOICES = [
        ('ENSINO_MEDIO_COMPLETO', 'Ensino Médio Completo'),
        ('ENSINO_TECNICO', 'Ensino Técnico'),
        ('GRADUACAO_COMPLETA', 'Graduação Completa'),
        ('GRADUACAO_INCOMPLETA', 'Graduação Incompleta'),
        ('POS_GRADUACAO_COMPLETA', 'Pós-Graduação Completa'),
        ('POS_GRADUACAO_INCOMPLETA', 'Pós-Graduação Incompleta'),
    ]

    NATURALIDADE_CHOICES = [
        # Pode ser livre, mas se quiser pode criar uma lista de cidades
    ]

    Estado_Civil = models.CharField(max_length=15, choices=ESTADO_CIVIL_CHOICES, blank=True)
    Naturalidade = models.CharField(max_length=50, blank=True)
    Nacionalidade = models.CharField(max_length=30, blank=True, default='Brasileiro')
    Sexo = models.CharField(max_length=1, choices=SEXO_CHOICES, blank=True)
    Escolaridade = models.CharField(max_length=32, choices=ESCOLARIDADE_CHOICES, blank=True)
    Nome_do_Pai = models.CharField(max_length=200, blank=True)
    Nome_da_Mãe = models.CharField(max_length=200, blank=True)
    Nome_do_Conjuge = models.CharField(max_length=200, blank=True)
    CPF_Conjuge = models.CharField(max_length=14, blank=True)

    # Dados de cadastro/endereço
    endereco = models.CharField(max_length=200, blank=True, verbose_name='Endereço')
    bairro = models.CharField(max_length=100, blank=True, verbose_name='Bairro')
    complemento = models.CharField(max_length=100, blank=True, verbose_name='Complemento')
    CEP = models.CharField(max_length=10, blank=True)
    cidade = models.CharField(max_length=100, blank=True, verbose_name='Cidade')
    ESTADOS_BR_CHOICES = [
        ('AC', 'Acre'), ('AL', 'Alagoas'), ('AP', 'Amapá'), ('AM', 'Amazonas'), ('BA', 'Bahia'), ('CE', 'Ceará'), ('DF', 'Distrito Federal'), ('ES', 'Espírito Santo'), ('GO', 'Goiás'), ('MA', 'Maranhão'), ('MT', 'Mato Grosso'), ('MS', 'Mato Grosso do Sul'), ('MG', 'Minas Gerais'), ('PA', 'Pará'), ('PB', 'Paraíba'), ('PR', 'Paraná'), ('PE', 'Pernambuco'), ('PI', 'Piauí'), ('RJ', 'Rio de Janeiro'), ('RN', 'Rio Grande do Norte'), ('RS', 'Rio Grande do Sul'), ('RO', 'Rondônia'), ('RR', 'Roraima'), ('SC', 'Santa Catarina'), ('SP', 'São Paulo'), ('SE', 'Sergipe'), ('TO', 'Tocantins'),
    ]
    estado = models.CharField(max_length=2, choices=ESTADOS_BR_CHOICES, blank=True, verbose_name='Estado')
    Telefone_Residencial = models.CharField(max_length=20, blank=True)
    Celular_Cooperado = PhoneNumberField(blank=True, region="BR")
    email_cooperado = models.EmailField(blank=True, null=True, verbose_name='e-mail cooperado')

    # Dados bancários e comerciais
    Banco = models.CharField(max_length=50, blank=True)
    Agencia = models.CharField(max_length=20, blank=True)
    Conta_Corrente = models.CharField(max_length=20, blank=True)
    Empresa_Trabalho = models.CharField(max_length=100, blank=True)
    Cargo = models.CharField(max_length=50, blank=True)
    # Novos campos solicitados
    Cargo_Contratado = models.CharField(max_length=100, blank=True)
    Cargo_Pretendido = models.CharField(max_length=100, blank=True)
    # Valor integralizado (texto livre - campos na planilha podem conter formatos variados)
    Valor_Integralizado = models.CharField(max_length=150, blank=True)
    # Campo externo/unique id vindo da planilha
    external_id = models.CharField(max_length=200, blank=True, db_index=True)
    # Campos adicionais solicitados pelo importador/planilha
    CTPS_Serie = models.CharField(max_length=50, blank=True)
    NIS_PIS = models.CharField(max_length=50, blank=True)
    Matricula = models.CharField(max_length=50, blank=True)
    Local_de_Cadastro = models.CharField(max_length=150, blank=True)
    Capital_social = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    email_gestor = models.EmailField(blank=True, null=True, verbose_name='e-mail gestor')
    # Campos financeiros/auxiliares (serão preenchidos posteriormente se necessário)
    parcela = models.CharField(max_length=50, blank=True)
    parcelas = models.CharField(max_length=100, blank=True)
    pix = models.CharField(max_length=100, blank=True)
    data_admissao = models.DateField(blank=True, null=True)
    salario = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)

    # Atividades profissionais (múltiplas opções)
    atividades = models.ManyToManyField(AtividadeProfissional, blank=True)

    # Documentação (múltiplos arquivos)
    documentacao = models.ManyToManyField(Documentacao, blank=True)

    # Flags (colunas de 'sim'/'não' na planilha)
    has_atestados = models.BooleanField(default=False)
    has_carteira_conselho = models.BooleanField(default=False)
    has_curriculo = models.BooleanField(default=False)
    has_descricao_especialidades = models.BooleanField(default=False)
    has_imagens = models.BooleanField(default=False)

    # Metadata da planilha (visível apenas para administradores na administração)
    criado_em_import = models.DateTimeField(blank=True, null=True)
    modificado_em_import = models.DateTimeField(blank=True, null=True)
    usuario_import = models.CharField(max_length=150, blank=True)

    # Status do cadastro
    is_active = models.BooleanField(default=True)

    # Indica se o cooperado está inadimplente (não pagou contribuições vencidas)
    is_inadimplente = models.BooleanField(default=False)
    data_adesao = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.Nome_do_Cooperado


# Modelo para registrar contribuições/pagamentos manuais
class Contribuicao(models.Model):
    STATUS_CHOICES = [
        ('PENDENTE', 'Pendente'),
        ('PAGO', 'Pago'),
        ('CANCELADO', 'Cancelado'),
    ]
    
    class Meta:
        indexes = [
            models.Index(fields=['status', '-data_vencimento']),
            models.Index(fields=['cooperado', 'status']),
            models.Index(fields=['-data_pagamento']),
        ]

    cooperado = models.ForeignKey(Cooperado, on_delete=models.CASCADE, related_name='contribuicoes')
    valor = models.DecimalField(max_digits=10, decimal_places=2)
    data_vencimento = models.DateField()
    data_pagamento = models.DateField(blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDENTE')
    comprovante = models.FileField(upload_to='comprovantes/', blank=True, null=True)
    observacoes = models.TextField(blank=True)
    registrado_por = models.CharField(max_length=150, blank=True, help_text='Usuário ou operador que registrou o pagamento')
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-data_vencimento', '-criado_em']

    def __str__(self):
        return f"Contribuição {self.cooperado.nome_completo} - {self.valor} ({self.status})"