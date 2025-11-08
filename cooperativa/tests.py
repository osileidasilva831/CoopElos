from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from django.contrib.auth.models import User
from decimal import Decimal
from .models import Cooperado, AtividadeProfissional, Documentacao, Contribuicao
from .forms import CooperadoForm

class CooperadoModelTest(TestCase):
    def setUp(self):
        self.cooperado = Cooperado.objects.create(
            nome_completo='João Silva',
            cpf='123.456.789-00',
            email='joao@example.com'
        )

    def test_cooperado_creation(self):
        self.assertEqual(self.cooperado.nome_completo, 'João Silva')
        self.assertTrue(isinstance(self.cooperado, Cooperado))
        self.assertEqual(str(self.cooperado), 'João Silva')

    def test_default_active_status(self):
        self.assertTrue(self.cooperado.is_active)
        self.assertFalse(self.cooperado.is_inadimplente)

    def test_cooperado_fields_optional(self):
        """Test that most fields are optional"""
        cooperado = Cooperado.objects.create(
            nome_completo='Maria Silva',
            cpf='987.654.321-00'
        )
        self.assertIsNone(cooperado.email)
        self.assertIsNone(cooperado.data_nascimento)
        self.assertEqual(cooperado.nacionalidade, 'Brasileiro')  # default value

class AtividadeProfissionalTest(TestCase):
    def setUp(self):
        self.atividade = AtividadeProfissional.objects.create(
            codigo='ENG001',
            nome='Engenheiro Civil'
        )

    def test_atividade_creation(self):
        self.assertEqual(self.atividade.codigo, 'ENG001')
        self.assertEqual(str(self.atividade), 'Engenheiro Civil')

    def test_codigo_unique(self):
        """Test that codigo field is unique"""
        with self.assertRaises(Exception):
            AtividadeProfissional.objects.create(
                codigo='ENG001',
                nome='Outro Engenheiro'
            )

class DocumentacaoTest(TestCase):
    def setUp(self):
        self.doc = Documentacao.objects.create(
            tipo='CURRICULO'
        )

    def test_documentacao_creation(self):
        self.assertEqual(self.doc.tipo, 'CURRICULO')
        self.assertEqual(str(self.doc), 'Currículo profissional adaptado ao padrão Engecoop')

    def test_tipo_choices(self):
        """Test that tipo field only accepts valid choices"""
        doc = Documentacao.objects.create(tipo='CARTEIRA_CONSELHO')
        self.assertEqual(doc.tipo, 'CARTEIRA_CONSELHO')
        
        from django.core.exceptions import ValidationError
        doc_invalid = Documentacao(tipo='TIPO_INVALIDO')
        with self.assertRaises(ValidationError):
            doc_invalid.full_clean()

class ContribuicaoTest(TestCase):
    def setUp(self):
        self.cooperado = Cooperado.objects.create(
            nome_completo='João Silva',
            cpf='123.456.789-00'
        )
        self.contribuicao = Contribuicao.objects.create(
            cooperado=self.cooperado,
            valor=Decimal('100.00'),
            data_vencimento=timezone.now().date()
        )

    def test_contribuicao_creation(self):
        self.assertEqual(self.contribuicao.valor, Decimal('100.00'))
        self.assertEqual(self.contribuicao.status, 'PENDENTE')
        self.assertIn('João Silva', str(self.contribuicao))

    def test_contribuicao_payment(self):
        """Test contributing payment workflow"""
        self.assertEqual(self.contribuicao.status, 'PENDENTE')
        
        # Mark as paid
        payment_date = timezone.now().date()
        self.contribuicao.status = 'PAGO'
        self.contribuicao.data_pagamento = payment_date
        self.contribuicao.save()
        
        # Refresh from DB
        self.contribuicao.refresh_from_db()
        self.assertEqual(self.contribuicao.status, 'PAGO')
        self.assertEqual(self.contribuicao.data_pagamento, payment_date)

class CooperadoFormTest(TestCase):
    def test_valid_form(self):
        data = {
            'nome_completo': 'João Silva',
            'cpf': '123.456.789-00',
            'celular_indicador': '',  # Empty string for optional phone field
            'email': '',  # Empty string for optional email
            'nacionalidade': 'Brasileiro',
            # All other fields are optional, so we don't need to include them
        }
        form = CooperadoForm(data=data)
        if not form.is_valid():
            print("Form errors:", form.errors)
        self.assertTrue(form.is_valid())

    def test_invalid_form(self):
        data = {
            'email': 'invalid-email',  # Invalid email format
            'cpf': '123456'  # Invalid CPF format
        }
        form = CooperadoForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('nome_completo', form.errors)  # Required field
        self.assertIn('email', form.errors)  # Invalid format

class ViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )

    def test_home_view_requires_login(self):
        response = self.client.get(reverse('cooperativa:home'))
        self.assertEqual(response.status_code, 302)  # Redirect to login
        
        # Login and try again
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('cooperativa:home'))
        self.assertEqual(response.status_code, 200)

    def test_cadastrar_cooperado_view(self):
        # Tenta acessar sem login primeiro
        response = self.client.get(reverse('cooperativa:cadastrar_cooperado'))
        self.assertEqual(response.status_code, 302)  # Redireciona para login
        
        # Faz login
        self.client.login(username='testuser', password='testpass123')
        
        # Acessa a página novamente
        response = self.client.get(reverse('cooperativa:cadastrar_cooperado'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'cooperativa/cooperado_form.html')
        
        # Test POST with valid data
        data = {
            'nome_completo': 'João Silva',
            'cpf': '123.456.789-00',
            'email': 'joao@example.com',
            'nacionalidade': 'Brasileiro',
            'celular_indicador': '+55 11 98765-4321'
        }
        response = self.client.post(reverse('cooperativa:cadastrar_cooperado'), data)
        if response.status_code != 302:
            # Se não redirecionou, o form provavelmente tem erros
            form = response.context['form']
            if form.errors:
                print("Form errors:", form.errors)
            if form.non_field_errors():
                print("Non-field errors:", form.non_field_errors())
        
        self.assertEqual(response.status_code, 302)  # Redirect after success
        self.assertTrue(Cooperado.objects.filter(nome_completo='João Silva').exists())
