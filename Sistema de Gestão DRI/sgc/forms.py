from django import forms
import json
from .widgets import ListaDinamicaWidget
from .models import Pessoa, Curso, Convenio, Instituicao, Pais, Edital, Candidatura, Candidatura_Entrada, Candidatura_Saida, Mobilidade
from datetime import date

import json
from datetime import date
from django import forms

from django import forms
from datetime import date
from .models import Pessoa
from .widgets import ListaDinamicaWidget

class PessoaForm(forms.ModelForm):
    email_institucional = forms.EmailField(required=False)
    email_pessoal = forms.EmailField(required=False)

    passaporte_numero = forms.CharField(required=False, label="Número do Passaporte")
    passaporte_validade = forms.DateField(
        required=False,
        label="Validade do Passaporte",
        widget=forms.DateInput(attrs={'type': 'date'})
    )

    telefones = forms.JSONField(required=False, widget=ListaDinamicaWidget())
    enderecos = forms.JSONField(required=False, widget=ListaDinamicaWidget())

    class Meta:
        model = Pessoa
        fields = [
            'cpf', 'nome', 'nome_pai', 'nome_mae', 'matricula',
            'genero', 'categoria', 'data_nascimento',
            'telefones', 'enderecos',
            'semestres_participados', 'cursando', 'proeficiencia',
        ]
        widgets = {
            'data_nascimento': forms.DateInput(attrs={'type': 'date'}),
            'telefones': ListaDinamicaWidget(),
            'enderecos': ListaDinamicaWidget(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Preencher campos “fantasmas”
        if self.instance:
            email = self.instance.email or {}
            self.fields['email_institucional'].initial = email.get('institucional', '')
            self.fields['email_pessoal'].initial = email.get('pessoal', '')

            passaporte = self.instance.passaporte or {}
            self.fields['passaporte_numero'].initial = passaporte.get('numero', '')
            self.fields['passaporte_validade'].initial = passaporte.get('validade', '')

    def clean(self):
        cleaned_data = super().clean()

        # Construir JSON do modelo
        cleaned_data['email'] = {
            'institucional': cleaned_data.get('email_institucional', ''),
            'pessoal': cleaned_data.get('email_pessoal', ''),
        }

        validade = cleaned_data.get('passaporte_validade')
        validade_str = validade.isoformat() if isinstance(validade, date) else ''
        cleaned_data['passaporte'] = {
            'numero': cleaned_data.get('passaporte_numero', ''),
            'validade': validade_str,
        }

        if cleaned_data.get('telefones') is None:
            cleaned_data['telefones'] = []
        if cleaned_data.get('enderecos') is None:
            cleaned_data['enderecos'] = []

        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)

        instance.email = {
            'institucional': self.cleaned_data.get('email_institucional', ''),
            'pessoal': self.cleaned_data.get('email_pessoal', '')
        }

        validade = self.cleaned_data.get('passaporte_validade')
        validade_str = validade.isoformat() if validade else ''
        instance.passaporte = {
            'numero': self.cleaned_data.get('passaporte_numero', ''),
            'validade': validade_str
        }

        instance.telefones = self.cleaned_data.get('telefones', [])
        instance.enderecos = self.cleaned_data.get('enderecos', [])

        if commit:
            instance.save()
        return instance





class CursoForm(forms.ModelForm):
    class Meta:
        model = Curso
        fields = ['nome', 'nivel_de_formacao', 'unidade', 'area']
        widgets = {
            'nivel_de_formacao': forms.Select(),
            'unidade': forms.Select(),
            'area': forms.Select(),
        }
        
        
class ConvenioForm(forms.ModelForm):
    # Campos originais em JSON escondidos
    campus_localizacao = forms.JSONField(widget=forms.HiddenInput(), required=False)
    vigencia = forms.JSONField(widget=forms.HiddenInput(), required=False)

    # Campos visíveis para preenchimento amigável
    longitude = forms.FloatField(label="Longitude", required=True)
    latitude = forms.FloatField(label="Latitude", required=True)
    vigencia_inicio = forms.DateField(
        label="Início da Vigência", 
        required=True, 
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    vigencia_fim = forms.DateField(
        label="Fim da Vigência", 
        required=True, 
        widget=forms.DateInput(attrs={'type': 'date'})
    )

    class Meta:
        model = Convenio
        fields = [
            'nome',
            'status',
            'taxas',
            'observacoes',
            'previsao_de_mobilidade',
            'campus_localizacao',
            'vigencia',
            'longitude',
            'latitude',
            'vigencia_inicio',
            'vigencia_fim',
            'exige_proeficiencia',
            'instituicao'
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Preenche valores iniciais se já houver instância
        if self.instance and self.instance.campus_localizacao:
            self.fields['longitude'].initial = self.instance.campus_localizacao.get('longitude', '')
            self.fields['latitude'].initial = self.instance.campus_localizacao.get('latitude', '')

        if self.instance and self.instance.vigencia:
            self.fields['vigencia_inicio'].initial = self.instance.vigencia.get('inicio', '')
            self.fields['vigencia_fim'].initial = self.instance.vigencia.get('fim', '')

    def clean(self):
        cleaned_data = super().clean()

        # Monta o JSON do campo campus_localizacao
        cleaned_data['campus_localizacao'] = {
            'longitude': cleaned_data.get('longitude'),
            'latitude': cleaned_data.get('latitude')
        }

        # Monta o JSON do campo vigencia
        inicio = cleaned_data.get('vigencia_inicio')
        fim = cleaned_data.get('vigencia_fim')

        if isinstance(inicio, date):
            inicio_str = inicio.isoformat()
        else:
            inicio_str = None

        if isinstance(fim, date):
            fim_str = fim.isoformat()
        else:
            fim_str = None

        if inicio and fim and inicio > fim:
            self.add_error('vigencia_inicio', 'Data de início deve ser anterior à data de fim.')

        cleaned_data['vigencia'] = {
            'inicio': inicio_str,
            'fim': fim_str
        }

        return cleaned_data
    
    
    
class InstituicaoForm(forms.ModelForm):
    emails = forms.JSONField(widget=forms.HiddenInput(), required=False)

    email_principal = forms.EmailField(required=False, label="Email Principal")
    email_secundario = forms.EmailField(required=False, label="Email Secundário")

    # usar os mesmos nomes do model (como no PessoaForm)
    telefones = forms.CharField(required=False, widget=ListaDinamicaWidget(), label="Telefones")
    logradouros = forms.CharField(required=False, widget=ListaDinamicaWidget(), label="Logradouros")

    class Meta:
        model = Instituicao
        fields = [
            'nome', 'sigla', 'cidade', 'site',
            'telefones', 'logradouros', 'emails',
            'email_principal', 'email_secundario','pais'
        ]
        widgets = {
            'telefones': ListaDinamicaWidget(),
            'logradouros': ListaDinamicaWidget(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.emails:
            self.fields['email_principal'].initial = self.instance.emails.get('principal','')
            self.fields['email_secundario'].initial = self.instance.emails.get('secundario','')

        # inicializa os campos de lista como JSON string (igual PessoaForm)
        self.fields['telefones'].initial = json.dumps(self.instance.telefones) if getattr(self.instance, 'telefones', None) else '[]'
        self.fields['logradouros'].initial = json.dumps(self.instance.logradouros) if getattr(self.instance, 'logradouros', None) else '[]'

    def clean(self):
        cleaned = super().clean()

        # Emails (dicionário)
        cleaned['emails'] = {
            'principal': cleaned.get('email_principal',''),
            'secundario': cleaned.get('email_secundario',''),
        }

        # Telefones: o widget pode postar como lista (getlist) ou como JSON string.
        raw_telefones = self.data.getlist('telefones') or [self.data.get('telefones','[]')]
        if len(raw_telefones) == 1:
            try:
                telefones = json.loads(raw_telefones[0])
            except (ValueError, TypeError):
                telefones = [raw_telefones[0]] if raw_telefones[0].strip() else []
        else:
            telefones = raw_telefones
        telefones = [t for t in telefones if t and str(t).strip()]
        cleaned['telefones'] = telefones

        # Logradouros (mesma lógica)
        raw_log = self.data.getlist('logradouros') or [self.data.get('logradouros','[]')]
        if len(raw_log) == 1:
            try:
                logradouros = json.loads(raw_log[0])
            except (ValueError, TypeError):
                logradouros = [raw_log[0]] if raw_log[0].strip() else []
        else:
            logradouros = raw_log
        logradouros = [l for l in logradouros if l and str(l).strip()]
        cleaned['logradouros'] = logradouros

        return cleaned
    
    
class PaisForm(forms.ModelForm):
    class Meta:
        model = Pais
        fields = '__all__'
        
class EditalForm(forms.ModelForm):
    periodo_de_inscricao = forms.JSONField(widget=forms.HiddenInput(), required=False)

    inicio = forms.DateField(
        label="Início do Período de Inscrição",
        required=True,
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    fim = forms.DateField(
        label="Fim do Período de Inscrição",
        required=True,
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    
    class Meta:
        model = Edital
        fields = [
            'titulo', 'numero_identificador', 'pdf', 'tem_bolsa', 'ano_de_publicacao',
            'instituicoes', 'inicio', 'fim', 'periodo_de_inscricao', 'saida'
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        if self.instance and self.instance.periodo_de_inscricao:
            self.fields['inicio'].initial = self.instance.periodo_de_inscricao.get('inicio', '')
            self.fields['fim'].initial = self.instance.periodo_de_inscricao.get('fim', '')

    def clean(self):
        cleaned_data = super().clean()
        
        inicio = cleaned_data.get('inicio')
        fim = cleaned_data.get('fim')
        
        if isinstance(inicio, date):
            inicio_str = inicio.isoformat()
        else:
            inicio_str = None
        if isinstance(fim, date):
            fim_str = fim.isoformat()
        else:
            fim_str = None
        
        if inicio and fim and inicio > fim:
            self.add_error('inicio', 'Data de início deve ser anterior à data de fim.')
        
        cleaned_data['periodo_de_inscricao'] = {
            'inicio': inicio_str,
            'fim': fim_str
        }
        return cleaned_data
class CandidaturaForm(forms.ModelForm):
    inscricao = forms.JSONField(widget=forms.HiddenInput(), required=False)

    inicio = forms.DateField(
        label="Início da Inscrição",
        required=True,
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    fim = forms.DateField(
        label="Fim da Inscrição",
        required=True,
        widget=forms.DateInput(attrs={'type': 'date'})
    )

    class Meta:
        model = Candidatura
        fields = [
            'pessoa',
            'edital',
            'instituicao_nome',
            'status',
            'observacoes',
            'dados_exportados',
            'campus_origem_destino',
            'inicio',
            'fim',
            'inscricao',  # campo real do modelo, mas oculto no form
        ]
        widgets = {
            'observacoes': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Preenche os campos "visuais" inicio e fim com base no JSON do modelo
        if self.instance and self.instance.inscricao:
            self.fields['inicio'].initial = self.instance.inscricao.get('inicio', '')
            self.fields['fim'].initial = self.instance.inscricao.get('fim', '')

    def clean(self):
        cleaned_data = super().clean()
        
        inicio = cleaned_data.get('inicio')
        fim = cleaned_data.get('fim')
        
        # Garantir que fiquem strings ISO
        inicio_str = inicio.isoformat() if isinstance(inicio, date) else None
        fim_str = fim.isoformat() if isinstance(fim, date) else None

        # Validação
        if inicio and fim and inicio > fim:
            self.add_error('inicio', 'Data de início deve ser anterior à data de fim.')
        
        # Monta o JSON do campo real
        cleaned_data['inscricao'] = {
            'inicio': inicio_str,
            'fim': fim_str
        }
        return cleaned_data
    
class CandidaturaEntradaForm(CandidaturaForm):
    class Meta(CandidaturaForm.Meta):
        model = Candidatura_Entrada
        fields = CandidaturaForm.Meta.fields + [
            'duracao',
            'carta_de_aceite',
            'cargo',
        ]


class CandidaturaSaidaForm(CandidaturaForm):
    class Meta(CandidaturaForm.Meta):
        model = Candidatura_Saida
        fields = CandidaturaForm.Meta.fields + [
            'coeficiente',
            'apto_a_colar_grau',
            'nota_da_candidatura',
            'curso_correspondente',
        ]
        

class MobilidadeForm(forms.ModelForm):
    inicio = forms.DateField(
        label="Início da Mobilidade",
        required=True,
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    fim = forms.DateField(
        label="Fim da Mobilidade",
        required=True,
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    semestre_inicio = forms.CharField(
        label="Semestre de Início",
        required=True,
        widget=forms.TextInput(attrs={'placeholder': 'YYYY-MM'})
    )
    semestre_fim = forms.CharField(
        label="Semestre de Fim",
        required=True,
        widget=forms.TextInput(attrs={'placeholder': 'YYYY-MM'})
    )

    class Meta:
        model = Mobilidade
        fields = [
            'candidatura',
            'status',
            'programa_de_mobilidade',
            'nome_orientador',
            'modalidade',
            'inicio',
            'fim',
            'semestre_inicio',
            'semestre_fim',
        ]
        exclude = ['tipo_de_mobilidade', 'periodo']  # esconde o JSON

    def save(self, commit=True):
        instance = super().save(commit=False)
        # monta o JSON automaticamente
        instance.periodo = {
            "inicio": str(self.cleaned_data['inicio']),
            "fim": str(self.cleaned_data['fim']),
            "semestre_inicio": self.cleaned_data['semestre_inicio'],
            "semestre_fim": self.cleaned_data['semestre_fim']
        }
        if commit:
            instance.save()
        return instance

