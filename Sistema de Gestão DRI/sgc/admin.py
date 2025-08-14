from django.contrib import admin
from .models import Pessoa, Curso, Idioma, PessoaIdioma, Convenio, Instituicao, Pais, Edital, Candidatura, Candidatura_Entrada, Candidatura_Saida, Mobilidade, Usuario
from .forms import PessoaForm, CursoForm, ConvenioForm, InstituicaoForm, PaisForm, EditalForm, CandidaturaForm, CandidaturaEntradaForm, CandidaturaSaidaForm, MobilidadeForm



class PessoaInline(admin.TabularInline):
    model = Pessoa
    fields = ('cpf', 'nome', 'matricula', 'genero', 'categoria')
    readonly_fields = ('cpf', 'nome', 'matricula','genero', 'categoria') 
    extra = 0  

@admin.register(Curso)
class CursoAdmin(admin.ModelAdmin):
    form = CursoForm
    list_display = ('nome', 'nivel_de_formacao', 'unidade', 'area')
    search_fields = ('nome',)
    list_filter = ('nivel_de_formacao', 'unidade', 'area')
    inlines = [PessoaInline]

@admin.register(Idioma)  
class IdiomaAdmin(admin.ModelAdmin):
    list_display = ('nome',)
    search_fields = ('nome',)
    
class Idioma_PessoaInline(admin.TabularInline):
    model = PessoaIdioma
    extra = 1
    fields = ('idioma', 'nivel')
    verbose_name = 'Idioma da Pessoa'
    verbose_name_plural = 'Idiomas da Pessoa'
    
class PessoaAdmin(admin.ModelAdmin):
    form = PessoaForm
    inlines = [Idioma_PessoaInline]


admin.site.register(Pessoa, PessoaAdmin)


class ConvenioInline(admin.TabularInline):
    model = Convenio
    extra = 1
    fields = ('nome', 'status', 'taxas', 'previsao_de_mobilidade')
    readonly_fields = ('nome', 'status', 'taxas', 'previsao_de_mobilidade')
    verbose_name = 'Convênio'
    verbose_name_plural = 'Convênios'


@admin.register(Convenio)
class ConvenioAdmin(admin.ModelAdmin):
    form = ConvenioForm

    list_display = ('nome', 'status', 'taxas', 'previsao_de_mobilidade')
    search_fields = ('nome',)
    list_filter = ('status', 'taxas', 'previsao_de_mobilidade')


@admin.register(Edital)
class EditalAdmin(admin.ModelAdmin):
    form = EditalForm
    fields = ['titulo', 'numero_identificador', 'pdf', 'tem_bolsa',
              'ano_de_publicacao', 'instituicoes', 'inicio', 'fim', 'periodo_de_inscricao', 'saida']
    filter_horizontal = ('instituicoes',)
    



@admin.register(Instituicao)
class InstituicaoAdmin(admin.ModelAdmin):
    form = InstituicaoForm
    list_display = ('nome','sigla','cidade','site')
    search_fields = ('nome','sigla','cidade')
    fieldsets = (
        (None, {'fields': ('nome','sigla','cidade','site','pais')}),
        ('Contatos', {'fields': ('telefones','logradouros','email_principal','email_secundario')}),
    )
    inlines = [ConvenioInline]

class InstituicaoInline(admin.TabularInline):
    model = Instituicao
    extra = 1
    fields = ('nome', 'sigla', 'cidade', 'site')
    readonly_fields = ('nome', 'sigla', 'cidade', 'site')
    verbose_name = 'Instituição'
    verbose_name_plural = 'Instituições'    
    
@admin.register(Pais)
class PaisAdmin(admin.ModelAdmin):
    form = PaisForm
    list_display = ('nome', 'sigla', 'continente')
    search_fields = ('nome', 'sigla')
    inlines = [InstituicaoInline]
    
    


@admin.register(Candidatura)
class CandidaturaAdmin(admin.ModelAdmin):
    form = CandidaturaForm
    list_display = ('pessoa', 'edital', 'status', 'campus_origem_destino', 'dados_exportados')
    list_filter = ('status', 'campus_origem_destino', 'dados_exportados')
    search_fields = ('pessoa__nome', 'edital__titulo', 'instituicao_nome')
    
    
@admin.register(Candidatura_Entrada)
class MobInAdmin(admin.ModelAdmin):
    form = CandidaturaEntradaForm
    list_display = ('pessoa', 'edital', 'status', 'duracao', 'campus_origem_destino')
    list_filter = ('status', 'campus_origem_destino')
    search_fields = ('pessoa__nome', 'edital__titulo', 'cargo')

    def get_model_perms(self, request):
        """Força nome amigável na seção do admin."""
        perms = super().get_model_perms(request)
        perms['name'] = "Mob In"
        return perms


@admin.register(Candidatura_Saida)
class MobOutAdmin(admin.ModelAdmin):
    form = CandidaturaSaidaForm
    list_display = ('pessoa', 'edital', 'status', 'coeficiente', 'campus_origem_destino')
    list_filter = ('status', 'campus_origem_destino', 'apto_a_colar_grau')
    search_fields = ('pessoa__nome', 'edital__titulo', 'curso_correspondente')

    def get_model_perms(self, request):
        """Força nome amigável na seção do admin."""
        perms = super().get_model_perms(request)
        perms['name'] = "Mob Out"
        return perms
    
@admin.register(Mobilidade)
class MobilidadeAdmin(admin.ModelAdmin):
    form = MobilidadeForm

@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display = ('user', )
