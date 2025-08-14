from django.db import models
from django.core.exceptions import ValidationError
from datetime import datetime
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


# Choice Fields
GENERO_CHOICES = [
    ('M', 'Masculino'),
    ('F', 'Feminino'),
]

CATEGORIA_CHOICES = [
    ('A', 'Aluno'),
    ('P', 'Professor'),
    ('E', 'Empregado'),
    ('O', 'Outros'),
]

NIVEL_FORMACAO_CHOICES = [
    ('G', 'Graduação'),
    ('P', 'Pós-graduação'),
    ('M', 'Mestrado'),
    ('D', 'Doutorado'),
]

UNIDADE_CHOICES = [
    ('OP', 'Ouro Preto'),
    ('Mariana', 'Mariana'),
    ('João Monlevade', 'João Monlevade'),
]

AREA_CHOICES = [
    ('C', 'Ciências Exatas'),
    ('H', 'Ciências Humanas'),
    ('B', 'Biológicas'),
    ('A', 'Artes'),
    ('S', 'Saúde'),
]

NIVEL_IDIOMA_CHOICES = [
    ('Iniciante', 'Iniciante'),
    ('Intermediário', 'Intermediário'),
    ('Avançado', 'Avançado'),
    ('Fluente', 'Fluente'),
]

STATUS_CONVENIO_CHOICES = [
    ('Ativo', 'Ativo'),
    ('Inativo', 'Inativo'),
    ('Pendente', 'Pendente'),
    ('Cancelado', 'Cancelado'),
]

CONTINENTE_CHOICES = [
    ('América', 'América'),
    ('África', 'África'),
    ('Ásia', 'Ásia'),
    ('Europa', 'Europa'),
    ('Oceania', 'Oceania'),
]
CANDIDATURA_STATUS_CHOICES = [
    ('Pendente', 'Pendente'),
    ('Aprovada', 'Aprovada'),
    ('Rejeitada', 'Rejeitada'),
]
MOBILIDADE_STATUS_CHOICES = [
    ('Iniciada', 'Iniciada'),
    ('Concluída', 'Concluída'),
    ('Cancelada', 'Cancelada'),
    ('Desistente', 'Desistente'),
]
PROGRAMAS_MOBILIDADE_CHOICES = [
    ('Erasmus+', 'Erasmus+'),
    ('Capes', 'Capes'),
    ('Cidadania Global', 'Cidadania Global'),
    ('Outros', 'Outros'),
]
MOBILIDADE_MODALIDADE_CHOICES = [
    ('Graduação', 'Graduação'),
    ('Pós-graduação', 'Pós-graduação'),
    ('Mestrado', 'Mestrado'),
    ('Doutorado', 'Doutorado'),
    ('Pesquisa', 'Pesquisa'),
    ('Estágio', 'Estágio'),
    ('Outros', 'Outros'),
]



# Relationships
class PessoaIdioma(models.Model):
    pessoa = models.ForeignKey('Pessoa', on_delete=models.CASCADE)
    idioma = models.ForeignKey('Idioma', on_delete=models.CASCADE)
    nivel = models.CharField(max_length=20, choices=NIVEL_IDIOMA_CHOICES, default='Iniciante')
    
    def __str__(self):
        return f"{self.pessoa.nome} - {self.idioma.nome} ({self.nivel})"

# Model Definitions

class Pais(models.Model):
    nome = models.CharField(max_length=100, unique=True, primary_key=True)
    nome_em_ingles = models.CharField(max_length=100, unique=True, blank=True, null=True)
    continente = models.CharField(max_length=50, choices=CONTINENTE_CHOICES, default='América')
    sigla = models.CharField(max_length=3, unique=True, blank=True, null=True)
    
    def __str__(self):
        return self.nome

class Idioma(models.Model):
    nome = models.CharField(max_length=50, unique=True, primary_key=True)
    
    def __str__(self):
        return self.nome

class Curso(models.Model):
    nome = models.CharField(max_length=100, primary_key=True, unique=True)
    nivel_de_formacao = models.CharField(max_length=1, choices=NIVEL_FORMACAO_CHOICES, default='G')
    unidade = models.CharField(max_length=50, choices=UNIDADE_CHOICES, default='OP')
    area = models.CharField(max_length=1, choices=AREA_CHOICES, default='C')
    
    def __str__(self):
        return self.nome

def default_email():
    return {"institucional": "", "pessoal": ""}

class Pessoa(models.Model):
    cpf = models.BigIntegerField(primary_key=True, unique=True)
    semestres_participados = models.IntegerField(default=0, null=True, blank=True)

    nome = models.CharField(max_length=100)
    nome_pai = models.CharField(max_length=100, null=True, blank=True)
    nome_mae = models.CharField(max_length=100, null=True, blank=True)
    matricula = models.CharField(max_length=50, unique=True, null=True, blank=True)
    genero = models.CharField(max_length=1, choices=GENERO_CHOICES, default='', blank=True, null=True)
    categoria = models.CharField(max_length=1, choices=CATEGORIA_CHOICES, default='', blank=True, null=True)

    data_nascimento = models.DateField(null=True, blank=True)

    email = models.JSONField(default=default_email)
    passaporte = models.JSONField(default=dict, blank=True)
    telefones = models.JSONField(default=list, blank=True)
    enderecos = models.JSONField(default=list, blank=True)

    cursando = models.ForeignKey(
        Curso,
        on_delete=models.PROTECT,
        related_name='pessoas',
        null=True,
        blank=True
    )

    proeficiencia = models.ManyToManyField(
        Idioma,
        through=PessoaIdioma,
        related_name='pessoas',
        blank=True
    )

    def clean(self):
        # --- Email ---
        email = self.email or {}
        for chave in ("institucional", "pessoal"):
            email.setdefault(chave, "")
        self.email = email  # garante que sempre exista

        # --- Passaporte ---
        passaporte = self.passaporte or {}
        if not isinstance(passaporte, dict):
            raise ValidationError({"__all__": "O campo passaporte deve ser um objeto JSON."})

        numero = passaporte.get('numero', '')
        validade = passaporte.get('validade')

        # Número obrigatório apenas se houver algum dado preenchido no passaporte
        if (numero == '' and validade not in [None, '']):
            raise ValidationError({"__all__": "O campo 'numero' do passaporte é obrigatório se houver validade preenchida."})

        if validade not in [None, '']:
            try:
                if isinstance(validade, str):
                    datetime.strptime(validade, '%Y-%m-%d')
            except Exception:
                raise ValidationError({"__all__": "A validade do passaporte deve estar no formato AAAA-MM-DD."})

        self.passaporte = passaporte

        # --- Telefones ---
        telefones = self.telefones or []
        if not isinstance(telefones, list):
            raise ValidationError({"telefones": "O campo telefones deve ser uma lista."})
        for num in telefones:
            if not isinstance(num, str):
                raise ValidationError({"telefones": "Os números de telefone devem ser strings."})
            if not (num.startswith('+') and num[1:].isdigit()) and not num.isdigit():
                raise ValidationError({"telefones": "Os números de telefone devem conter apenas dígitos ou começar com '+' seguido de dígitos."})
        self.telefones = telefones

        # --- Endereços ---
        enderecos = self.enderecos or []
        if not isinstance(enderecos, list):
            raise ValidationError({"enderecos": "O campo endereços deve ser uma lista."})
        for endereco in enderecos:
            if not isinstance(endereco, str):
                raise ValidationError({"enderecos": "Cada endereço deve ser uma string."})
        self.enderecos = enderecos

    def __str__(self):
        return self.nome
class Convenio(models.Model):
    nome = models.CharField(max_length=100, unique=True, primary_key=True)
    status = models.CharField(max_length=10, choices=STATUS_CONVENIO_CHOICES, default='Ativo')
    taxas = models.BooleanField(default=False, help_text="Indica se há taxas associadas ao convênio.")
    observacoes = models.TextField(blank=True, null=True, help_text="Descreva as observações do convênio.", default="Sem Observações")
    previsao_de_mobilidade = models.BooleanField(default=False, help_text="Indica se há previsão de mobilidade para o convênio.")
    
    campus_localizacao = models.JSONField(default=dict, help_text="Deve conter 'longitude' e 'latitude'")
    vigencia = models.JSONField(default=dict, help_text="Deve conter 'inicio' e 'fim' como datas no formato YYYY-MM-DD")
    
    exige_proeficiencia = models.ForeignKey(
        Idioma,
        on_delete=models.PROTECT,
        related_name='convenios',
        null=True,
        blank=True
    )
    
    instituicao = models.ForeignKey(
        'Instituicao',
        on_delete=models.CASCADE,
        related_name='convenios',
        null=True,
        blank=True
    )
    
    
    def clean(self):
        # Validação campus_localizacao
        loc = self.campus_localizacao or {}
        if not isinstance(loc, dict):
            raise ValidationError({'campus_localizacao': 'Deve ser um objeto JSON contendo longitude e latitude.'})
        if 'longitude' not in loc or 'latitude' not in loc:
            raise ValidationError({'campus_localizacao': 'Deve conter as chaves longitude e latitude.'})
        try:
            float(loc['longitude'])
            float(loc['latitude'])
        except (ValueError, TypeError):
            raise ValidationError({'campus_localizacao': 'Longitude e latitude devem ser números.'})
        
        # Validação vigencia
        vig = self.vigencia or {}
        if not isinstance(vig, dict):
            raise ValidationError({'vigencia': 'Deve ser um objeto JSON contendo inicio e fim.'})
        if 'inicio' not in vig or 'fim' not in vig:
            raise ValidationError({'vigencia': 'Deve conter as chaves inicio e fim.'})
        try:
            inicio = datetime.strptime(vig['inicio'], '%Y-%m-%d')
            fim = datetime.strptime(vig['fim'], '%Y-%m-%d')
            if inicio > fim:
                raise ValidationError({'vigencia': 'Data de início deve ser anterior à data de fim.'})
        except (ValueError, TypeError):
            raise ValidationError({'vigencia': 'As datas inicio e fim devem estar no formato YYYY-MM-DD.'})
    
    def __str__(self):
        return self.nome


class Instituicao(models.Model):
    nome = models.CharField(max_length=100, unique=True, primary_key=True)
    sigla = models.CharField(max_length=10, unique=True, blank=True, null=True)
    cidade = models.CharField(max_length=50, blank=True, null=True)
    site = models.URLField(blank=True, null=True)
    
    telefones = models.JSONField(default=list)    # Lista de strings (telefones)
    logradouros = models.JSONField(default=list)  # Lista de strings (endereços)
    emails = models.JSONField(default=dict)  # Lista de emails.
    
    pais = models.ForeignKey(
        Pais,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='localiza_se'
    )
    
    
    def clean(self):
        # Validação telefones
        if not isinstance(self.telefones, list):
            raise ValidationError({"telefones": "O campo telefones deve ser uma lista."})
        for numero in self.telefones:
            if not isinstance(numero, str):
                raise ValidationError({"telefones": "Os números de telefone devem ser strings."})
            if not (numero.startswith('+') and numero[1:].isdigit()) and not numero.isdigit():
                raise ValidationError({
                    "telefones": "Os números de telefone devem conter apenas dígitos ou começar com '+' seguido de dígitos."
                })
        # Validação logradouros
        if not isinstance(self.logradouros, list):
            raise ValidationError({"logradouros": "O campo logradouros deve ser uma lista."})
        for endereco in self.logradouros:
            if not isinstance(endereco, str):
                raise ValidationError({"logradouros": "Cada logradouro deve ser uma string."})
        # Validação emails
        if not isinstance(self.emails, dict):
            raise ValidationError({"emails": "O campo emails deve ser um objeto JSON."})
        for key, value in self.emails.items():
            if not isinstance(value, str):
                raise ValidationError({"emails": f"O valor do email '{key}' deve ser uma string."})
            if '@' not in value or '.' not in value:
                raise ValidationError({"emails": f"O email '{value}' não é válido."})
            
    def __str__(self):
        return self.nome
    

    
    
    
    
    
class Edital(models.Model):
    titulo = models.CharField(max_length=100)
    numero_identificador = models.CharField(max_length=50, unique=True, primary_key=True)
    pdf = models.FileField(upload_to='editais/')
    tem_bolsa = models.BooleanField(default=False, help_text="Indica se o edital oferece bolsa.")
    ano_de_publicacao = models.IntegerField(help_text="Ano em que o edital foi publicado.")
    periodo_de_inscricao = models.JSONField(default=dict, help_text="Deve conter 'inicio' e 'fim' como datas no formato YYYY-MM-DD")
    saida = models.BooleanField(default=False, help_text="Indica se o edital é para candidatura de saída.")
    instituicoes = models.ManyToManyField(
        Instituicao,
        related_name='Participa',
        blank=True
    )
    
    def clean(self):
        # Validação periodo_de_inscricao
        periodo = self.periodo_de_inscricao or {}
        if not isinstance(periodo, dict):
            raise ValidationError({'periodo_de_inscricao': 'Deve ser um objeto JSON contendo inicio e fim.'})
        if 'inicio' not in periodo or 'fim' not in periodo:
            raise ValidationError({'periodo_de_inscricao': 'Deve conter as chaves inicio e fim.'})
        try:
            inicio = datetime.strptime(periodo['inicio'], '%Y-%m-%d')
            fim = datetime.strptime(periodo['fim'], '%Y-%m-%d')
            if inicio > fim:
                raise ValidationError({'periodo_de_inscricao': 'Data de início deve ser anterior à data de fim.'})
        except (ValueError, TypeError):
            raise ValidationError({'periodo_de_inscricao': 'As datas inicio e fim devem estar no formato YYYY-MM-DD.'})
    
    def __str__(self):
        return self.titulo
    
    
        
class Candidatura(models.Model):
    id = models.AutoField(primary_key=True)
    
    pessoa = models.ForeignKey(Pessoa, on_delete=models.CASCADE, related_name='relizada_por')
    edital = models.ForeignKey(Edital, on_delete=models.CASCADE, related_name='tem')
    
    instituicao_nome = models.CharField(max_length=100, blank=True, null=True, help_text="Nome da instituição onde a candidatura foi feita.")
    status = models.CharField(max_length=20, choices=CANDIDATURA_STATUS_CHOICES, default='Pendente', help_text="Status da candidatura.")
    observacoes = models.TextField(blank=True, null=True, help_text="Observações adicionais sobre a candidatura.")
    dados_exportados = models.BooleanField(default=False, help_text="Indica se os dados da candidatura foram exportados.")
    campus_origem_destino = models.CharField(max_length=50, choices=UNIDADE_CHOICES, default='OP', help_text="Campus de origem ou destino da candidatura.")
    
    inscricao = models.JSONField(default=dict, help_text="Deve conter 'inicio' e 'fim' como datas no formato YYYY-MM-DD")
    
    def clean(self):
        # Validação inscricao
        inscricao = self.inscricao or {}
        if not isinstance(inscricao, dict):
            raise ValidationError({'inscricao': 'Deve ser um objeto JSON contendo inicio e fim.'})
        if 'inicio' not in inscricao or 'fim' not in inscricao:
            raise ValidationError({'inscricao': 'Deve conter as chaves inicio e fim.'})
        try:
            inicio = datetime.strptime(inscricao['inicio'], '%Y-%m-%d')
            fim = datetime.strptime(inscricao['fim'], '%Y-%m-%d')
            if inicio > fim:
                raise ValidationError({'inscricao': 'Data de início deve ser anterior à data de fim.'})
        except (ValueError, TypeError):
            raise ValidationError({'inscricao': 'As datas inicio e fim devem estar no formato YYYY-MM-DD.'})
        
    
    def __str__(self):
        return f"{self.pessoa.nome} - {self.edital.titulo} ({self.status})"
    
class Candidatura_Entrada(Candidatura):
    """
    Classe para representar uma candidatura de entrada.
    Herda de Candidatura
    """
    
    duracao = models.IntegerField(help_text="Duração da candidatura em meses.")
    carta_de_aceite = models.FileField(upload_to='candidaturas_entrada/', blank=True, null=True, help_text="Carta de aceite da candidatura.")
    cargo = models.CharField(max_length=100, blank=True, null=True, help_text="Cargo ou função na instituição de destino.")
    
    class Meta:
        verbose_name = 'Candidatura de Entrada'
        verbose_name_plural = 'Candidaturas de Entrada'
        
class Candidatura_Saida(Candidatura):
    """
    Classe para representar uma candidatura de saída.
    Herda de Candidatura
    """
    
    coeficiente = models.FloatField(help_text="Coeficiente de rendimento acadêmico da candidatura.")
    apto_a_colar_grau = models.BooleanField(default=False, help_text="Indica se o aluno está apto a colar grau.")
    nota_da_candidatura = models.FloatField(help_text="Nota da candidatura, se aplicável.")
    curso_correspondente = models.CharField(max_length=100, blank=True, null=True, help_text="Curso correspondente na instituição de destino.")
    
    class Meta:
        verbose_name = 'Candidatura de Saída'
        verbose_name_plural = 'Candidaturas de Saída'
        
        
class Mobilidade(models.Model):
    candidatura = models.OneToOneField(
        Candidatura,
        on_delete=models.CASCADE,
        related_name='resultado',
        null =False,
        blank=False,
    )

    id = models.AutoField(primary_key=True)
    status = models.CharField(
        max_length=20,
        choices=MOBILIDADE_STATUS_CHOICES,
        default='Iniciada',
        help_text="Status da mobilidade."
    )
    programa_de_mobilidade = models.CharField(
        max_length=50,
        choices=PROGRAMAS_MOBILIDADE_CHOICES,
        default='Erasmus+',
        help_text="Programa de mobilidade associado."
    )
    tipo_de_mobilidade = models.CharField(
        max_length=20,
        choices=[('Entrada', 'Entrada'), ('Saída', 'Saída')],
        editable=False,  # não editável no admin
        blank=True,
        null=True,
        help_text="Tipo de mobilidade (Entrada ou Saída)."
    )
    data = models.JSONField(default=dict,        help_text="Deve conter 'inicio' e 'fim' como datas no formato YYYY-MM-DD")
    semestres = models.JSONField(default=dict, help_text="Deve conter 'inicio' e 'fim' como semestres no formato YYYY-MM")
    
    nome_orientador = models.CharField(max_length=100,blank=True,null=True,help_text="Nome do orientador na instituição de destino.")
    modalidade = models.CharField( max_length=20,choices=MOBILIDADE_MODALIDADE_CHOICES,default='Graduação',help_text="Modalidade da mobilidade.")



    class Meta:
        verbose_name = 'Mobilidade'
        verbose_name_plural = 'Mobilidades'

    def __str__(self):
        return f"Mobilidade - {self.candidatura}"

    @property
    def tipo(self):
        if hasattr(self.candidatura, 'candidatura_entrada'):
            return "Mob In"
        elif hasattr(self.candidatura, 'candidatura_saida'):
            return "Mob Out"
        return "Desconhecido"

    @property
    def candidatura_especifica(self):
        """Retorna a instância real (Mob In ou Mob Out)."""
        if hasattr(self.candidatura, 'candidatura_entrada'):
            return self.candidatura.candidatura_entrada
        elif hasattr(self.candidatura, 'candidatura_saida'):
            return self.candidatura.candidatura_saida

    def save(self, *args, **kwargs):
        # Apenas define o tipo na primeira criação
        if not self.pk:  
            if hasattr(self.candidatura, 'candidatura_entrada'):
                self.tipo_de_mobilidade = 'Entrada'
            elif hasattr(self.candidatura, 'candidatura_saida'):
                self.tipo_de_mobilidade = 'Saída'
        super().save(*args, **kwargs)



class Usuario(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='usuario')
    pessoa = models.ForeignKey('Pessoa', on_delete=models.CASCADE, related_name='usuario', null=True, blank=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.username
    
# Cria um usuário associado ao modelo User sempre que um novo usuário é criado
@receiver(post_save, sender=User)
def criar_usuario(sender, instance, created, **kwargs):
    if created:
        Usuario.objects.create(user=instance)