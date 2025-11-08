from django import forms
from phonenumber_field.formfields import PhoneNumberField as PhoneFormField
from .models import Cooperado, Documentacao, AtividadeProfissional


class CooperadoForm(forms.ModelForm):
    # Re-declare phone fields to attach placeholder via widget attrs
    Celular_Cooperado = PhoneFormField(
        required=True,
        label="Celular do Cooperado*", 
        widget=forms.TextInput(attrs={
            'placeholder': '(00) 00000-0000',
            'class': 'vTextField',
            'data-mask': 'phone-br',
    }))
    
    Celular_Indicador = PhoneFormField(
        required=False,
        label="Celular do Indicador", 
        widget=forms.TextInput(attrs={
            'placeholder': '(00) 00000-0000',
            'class': 'vTextField',
            'data-mask': 'phone-br',
    }))
    
    Telefone_Residencial = PhoneFormField(
        required=False,
        label="Telefone Residencial", 
        widget=forms.TextInput(attrs={
            'placeholder': '(00) 0000-0000',
            'class': 'vTextField',
            'data-mask': 'phone-br-landline',
    }))
    
    CPF_Cooperado = forms.CharField(
        required=True,
        label="CPF do Cooperado*", 
        widget=forms.TextInput(attrs={
            'placeholder': '000.000.000-00',
            'class': 'vTextField',
            'data-mask': 'cpf',
    }))
    
    CPF_Conjuge = forms.CharField(
        required=False,
        label="CPF do Cônjuge", 
        widget=forms.TextInput(attrs={
            'placeholder': '000.000.000-00',
            'class': 'vTextField',
            'data-mask': 'cpf',
    }))
    
    Nascimento = forms.DateField(
        required=True,
        label="Data de Nascimento*",
        input_formats=['%d/%m/%Y'],
        widget=forms.TextInput(attrs={
            'placeholder': 'dd/mm/aaaa',
            'class': 'vTextField',
            'data-mask': 'mask:99/99/9999',
    }))
    
    data_admissao = forms.DateField(
        required=False,
        label="Data de Admissão",
        input_formats=['%d/%m/%Y'],
        widget=forms.TextInput(attrs={
            'placeholder': 'dd/mm/aaaa',
            'class': 'vTextField',
            'data-mask': 'mask:99/99/9999',
    }))
    
    CEP = forms.CharField(
        required=True,
        label="CEP*",
        widget=forms.TextInput(attrs={
            'placeholder': '00000-000',
            'class': 'vTextField',
            'data-mask': 'cep',
    }))

    class Meta:
        model = Cooperado
        fields = '__all__'
        exclude = ('external_id', 'criado_em_import', 'modificado_em_import', 'usuario_import',
                  'has_atestados', 'has_carteira_conselho', 'has_curriculo', 
                  'has_descricao_especialidades', 'has_imagens')
        
        # Configura os widgets personalizados
        widgets = {
            'documentacao': forms.CheckboxSelectMultiple(),
            'atividades': forms.CheckboxSelectMultiple(),
            'Nome_do_Cooperado': forms.TextInput(attrs={'class': 'form-control', 'required': True}),
            'RG': forms.TextInput(attrs={'class': 'form-control', 'required': True}),
            'endereco': forms.TextInput(attrs={'class': 'form-control', 'required': True}),
            'bairro': forms.TextInput(attrs={'class': 'form-control', 'required': True}),
            'cidade': forms.TextInput(attrs={'class': 'form-control', 'required': True}),
            'estado': forms.Select(attrs={'class': 'form-control', 'required': True}),
            'email_cooperado': forms.EmailInput(attrs={'class': 'form-control', 'required': True}),
        }

        # Configura os labels personalizados
        labels = {
            'Nome_do_Cooperado': 'Nome do Cooperado*',
            'RG': 'RG*',
            'Nome_do_Pai': 'Nome do Pai',
            'Nome_da_Mãe': 'Nome da Mãe',
            'Nome_do_Indicador': 'Nome do Indicador',
            'endereco': 'Endereço*',
            'bairro': 'Bairro*',
            'cidade': 'Cidade*',
            'estado': 'Estado*',
            'email_cooperado': 'E-mail do Cooperado*',
            'email_indicador': 'E-mail do Indicador',
            'email_gestor': 'E-mail do Gestor',
            'Empresa_Trabalho': 'Empresa onde Trabalha',
            'Cargo': 'Cargo',
            'Capital_social': 'Capital Social (R$)',
            'Local_de_Cadastro': 'Local do Cadastro',
            'atividades': 'Atividades Profissionais',
            'documentacao': 'Documentos Entregues',
        }

    class Media:
        js = (
            'https://cdn.jsdelivr.net/npm/inputmask@5.0.8/dist/inputmask.min.js',
            'cooperativa/js/admin-inputmask-init.js',
        )
