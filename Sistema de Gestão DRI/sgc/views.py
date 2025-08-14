from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponseForbidden
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from .models import Usuario, Pessoa, PessoaIdioma,Edital, Candidatura, Mobilidade, Convenio, Instituicao
from django.shortcuts import get_object_or_404
from django.contrib import messages
from .forms import PessoaForm, CandidaturaEntradaForm, CandidaturaSaidaForm, EditalForm, InstituicaoForm, ConvenioForm, CandidaturaForm, MobilidadeForm
import time
from django.forms import inlineformset_factory

@login_required
def excluir_convenio(request, nome):
    if not request.user.is_superuser:
        return HttpResponseForbidden("Acesso negado.")

    convenio = get_object_or_404(Convenio, pk=nome)

    if request.method == "POST":
        convenio.delete()
        messages.success(request, f"Convênio '{nome}' excluído com sucesso.")
        return redirect('listar_convenios')

    return render(request, 'confirmar_exclusao.html', {'convenio': convenio})


@login_required
def editar_convenio(request, nome):
    convenio = get_object_or_404(Convenio, pk=nome)

    if request.method == 'POST':
        form = ConvenioForm(request.POST, instance=convenio)
        if form.is_valid():
            form.save()
            messages.success(request, "Convênio atualizado com sucesso.")
            return redirect('listar_convenios')
    else:
        form = ConvenioForm(instance=convenio)

    return render(request, 'criar_convenio.html', {'form': form, 'editar': True})


@login_required
def listar_convenios(request):
    convenios = Convenio.objects.all().order_by('nome')
    return render(request, 'listar_convenios.html', {'convenios': convenios})

@login_required
def criar_convenio(request):
    if not request.user.is_superuser:
        return redirect('dashboard')  # só superusuário pode acessar

    if request.method == 'POST':
        form = ConvenioForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Convênio criado com sucesso!")
            return redirect('dashboard')
    else:
        form = ConvenioForm()

    return render(request, 'criar_convenio.html', {'form': form})

@login_required
def registrar_instituicao(request):
    if not request.user.is_superuser:
        return redirect('dashboard')  # só superusuário pode acessar

    if request.method == 'POST':
        form = InstituicaoForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Instituição registrada com sucesso!")
            return redirect('dashboard')
    else:
        form = InstituicaoForm()

    return render(request, 'registrar_instituicao.html', {'form': form})



def superuser_required(view_func):
    return user_passes_test(lambda u: u.is_superuser)(view_func)

@superuser_required
def criar_edital(request, edital_id=None):
    """
    Cria ou edita um edital.
    Se edital_id for fornecido, edita o edital existente.
    """
    if edital_id:
        edital = get_object_or_404(Edital, pk=edital_id)
    else:
        edital = None

    if request.method == 'POST':
        form = EditalForm(request.POST, request.FILES, instance=edital)
        if form.is_valid():
            form.save()
            return redirect('ver_editais')
    else:
        form = EditalForm(instance=edital)

    return render(request, 'criar_edital.html', {'form': form})


@login_required
@superuser_required
def revisar_candidaturas(request):
    # Lista todas candidaturas
    candidaturas = Candidatura.objects.all().order_by('id')
    return render(request, 'revisar_candidaturas.html', {'candidaturas': candidaturas})


@login_required
@superuser_required
def editar_candidatura(request, id):
    candidatura = get_object_or_404(Candidatura, id=id)

    # Determinar o formulário correto
    if hasattr(candidatura, 'candidatura_entrada'):
        form_class = CandidaturaEntradaForm
    elif hasattr(candidatura, 'candidatura_saida'):
        form_class = CandidaturaSaidaForm
    else:
        form_class = CandidaturaForm

    if request.method == 'POST':
        form = form_class(request.POST, request.FILES, instance=candidatura)
        if form.is_valid():
            form.save()
            messages.success(request, 'Candidatura atualizada com sucesso!')
            return redirect('revisar_candidaturas')
    else:
        form = form_class(instance=candidatura)

    return render(request, 'editar_candidatura.html', {'form': form, 'candidatura': candidatura})


@login_required
@superuser_required
def excluir_candidatura(request, id):
    candidatura = get_object_or_404(Candidatura, id=id)
    if request.method == 'POST':
        candidatura.delete()
        messages.success(request, 'Candidatura excluída com sucesso!')
        return redirect('revisar_candidaturas')
    return render(request, 'confirmar_exclusao.html', {'obj': candidatura, 'tipo': 'candidatura'})


@login_required
@superuser_required
def transformar_mobilidade(request, id):
    candidatura = get_object_or_404(Candidatura, id=id)

    # Se já existe uma mobilidade, redireciona
    if hasattr(candidatura, 'mobilidade'):
        messages.warning(request, 'Essa candidatura já foi transformada em mobilidade.')
        return redirect('revisar_candidaturas')

    if request.method == 'POST':
        form = MobilidadeForm(request.POST, instance=Mobilidade(candidatura=candidatura))
        if form.is_valid():
            form.save()
            messages.success(request, 'Candidatura transformada em mobilidade com sucesso!')
            return redirect('revisar_candidaturas')
    else:
        # Inicializa form com datas do JSON da candidatura
        inicio = candidatura.inscricao.get('inicio')
        fim = candidatura.inscricao.get('fim')
        form = MobilidadeForm(initial={'inicio': inicio, 'fim': fim})

    return render(request, 'transformar_mobilidade.html', {
        'form': form,
        'candidatura': candidatura
    })



@login_required
@superuser_required
def revisar_mobilidades(request):
    mobilidades = Mobilidade.objects.all().order_by('id')
    return render(request, 'revisar_mobilidades.html', {'mobilidades': mobilidades})


@login_required
@superuser_required
def editar_mobilidade(request, pk):
    mobilidade = get_object_or_404(Mobilidade, pk=pk)

    if request.method == "POST":
        form = MobilidadeForm(request.POST, instance=mobilidade)
        if form.is_valid():
            form.save()
            messages.success(request, "Mobilidade atualizada com sucesso.")
            return redirect('revisar_mobilidades')
    else:
        form = MobilidadeForm(instance=mobilidade)

    return render(request, 'editar_mobilidade.html', {'form': form, 'mobilidade': mobilidade})


@login_required
@superuser_required
def excluir_mobilidade(request, pk):
    mobilidade = get_object_or_404(Mobilidade, pk=pk)
    if request.method == "POST":
        mobilidade.delete()
        messages.success(request, "Mobilidade excluída com sucesso.")
        return redirect('revisar_mobilidades')

    return render(request, 'confirmar_exclusao.html', {'obj': mobilidade, 'tipo': 'mobilidade'})




@login_required
def candidatura_entrada(request, numero_edital):
    edital = get_object_or_404(Edital, numero_identificador=numero_edital)

    if request.method == 'POST':
        form = CandidaturaEntradaForm(request.POST, request.FILES)
        if form.is_valid():
            candidatura = form.save(commit=False)
            candidatura.edital = edital
            candidatura.pessoa = request.user.usuario.pessoa
            candidatura.save()
            return redirect('ver_editais')
    else:
        form = CandidaturaEntradaForm(initial={'edital': edital, 'pessoa': request.user.usuario.pessoa})

    return render(request, 'candidatura_form.html', {'form': form, 'edital': edital})


@login_required
def candidatura_saida(request, numero_edital):
    edital = get_object_or_404(Edital, numero_identificador=numero_edital)

    if request.method == 'POST':
        form = CandidaturaSaidaForm(request.POST, request.FILES)
        if form.is_valid():
            candidatura = form.save(commit=False)
            candidatura.edital = edital
            candidatura.pessoa = request.user.usuario.pessoa
            candidatura.save()
            return redirect('ver_editais')
    else:
        form = CandidaturaSaidaForm(initial={'edital': edital, 'pessoa': request.user.usuario.pessoa})

    return render(request, 'candidatura_form.html', {'form': form, 'edital': edital})


@login_required
def minhas_mobilidades(request):
    usuario = getattr(request.user, 'usuario', None)
    mobilidades = []

    if usuario and usuario.pessoa:
        mobilidades = Mobilidade.objects.filter(candidatura__pessoa=usuario.pessoa).order_by('-id')

    return render(request, 'minhas_mobilidades.html', {
        'mobilidades': mobilidades,
    })

@login_required
def minhas_candidaturas(request):
    usuario = getattr(request.user, 'usuario', None)
    candidaturas = []

    if usuario and usuario.pessoa:
        candidaturas = Candidatura.objects.filter(pessoa=usuario.pessoa).order_by('-id')

    return render(request, 'minhas_candidaturas.html', {
        'candidaturas': candidaturas,
    })

@login_required
def ver_editais(request):
    editais = Edital.objects.all().order_by('-ano_de_publicacao')
    return render(request, 'ver_editais.html', {'editais': editais})

def meu_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
    return render(request, 'login.html')


@login_required
def dashboard(request):
    usuario = getattr(request.user, 'usuario', None)
    pessoa_incompleta = True
    if usuario and usuario.pessoa:
        pessoa_incompleta = False

    return render(request, 'dashboard.html', {
        'usuario': usuario,
        'pessoa_incompleta': pessoa_incompleta,
    })


def registrar(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password1 = request.POST['password1']
        password2 = request.POST['password2']

        if password1 != password2:
            return render(request, 'registro.html', {'error': 'As senhas não coincidem.'})

        if User.objects.filter(username=username).exists():
            return render(request, 'registro.html', {'error': 'Usuário já existe.'})

        user = User.objects.create_user(username=username, email=email, password=password1)
        login(request, user)  # já loga após registrar
        return redirect('dashboard')

    return render(request, 'registro.html')

# Formset para Idiomas
PessoaIdiomaFormSet = inlineformset_factory(
    Pessoa,
    PessoaIdioma,
    fields=('idioma', 'nivel'),
    extra=1,
    can_delete=True
)

@login_required
def meus_dados(request):
    usuario = getattr(request.user, 'usuario', None)
    if not usuario:
        usuario = Usuario.objects.create(user=request.user)

    # garante que Pessoa exista
    if not usuario.pessoa:
        timestamp_cpf = int(time.time())
        pessoa = Pessoa(
            cpf=timestamp_cpf,
            nome=request.user.username,
            email={"institucional": "", "pessoal": ""},
            passaporte={"numero": f"TEMP-{timestamp_cpf}", "validade": ""},
            telefones=[],
            enderecos=[]
        )
        pessoa.save()
        usuario.pessoa = pessoa
        usuario.save()
    else:
        pessoa = usuario.pessoa

    # POST
    if request.method == 'POST':
        form = PessoaForm(request.POST, instance=pessoa)
        formset = PessoaIdiomaFormSet(request.POST, instance=pessoa)

        if form.is_valid() and formset.is_valid():
            pessoa = form.save(commit=False)

            # Atualiza emails
            pessoa.email = {
                'institucional': form.cleaned_data.get('email_institucional', pessoa.email.get('institucional','')),
                'pessoal': form.cleaned_data.get('email_pessoal', pessoa.email.get('pessoal','')),
            }

            # Atualiza passaporte convertendo date em string
            validade = form.cleaned_data.get('passaporte_validade')
            pessoa.passaporte = {
                'numero': form.cleaned_data.get('passaporte_numero', pessoa.passaporte.get('numero','TEMP')),
                'validade': validade.isoformat() if validade else ''
            }

            request.user.email = pessoa.email['institucional']
            request.user.save()

            pessoa.save()
            formset.save()
            return redirect('dashboard')

        else:
            # imprime erros no console para debug
            print("Form errors:", form.errors)
            print("Formset errors:", formset.errors)
            print("Formset non-field errors:", formset.non_form_errors())

    else:
        form = PessoaForm(instance=pessoa)
        formset = PessoaIdiomaFormSet(instance=pessoa)

    return render(request, 'meus_dados.html', {
        'form': form,
        'formset': formset,
        'pessoa_incompleta': False,
    })