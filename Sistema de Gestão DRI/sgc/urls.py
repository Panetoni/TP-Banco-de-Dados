from django.urls import path
from . import views
from django.contrib.auth.views import LogoutView
urlpatterns = [
    path('', views.meu_login, name='login'),
    path('registro/', views.registrar, name='registro'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('logout/', LogoutView.as_view(next_page=''), name='logout'),
    path('meus-dados/', views.meus_dados, name='meus_dados'),
    path('editais/', views.ver_editais, name='ver_editais'),
    path('minhas-candidaturas/', views.minhas_candidaturas, name='minhas_candidaturas'),
    path('minhas-mobilidades/', views.minhas_mobilidades, name='minhas_mobilidades'),
    path('candidatura/entrada/<str:numero_edital>/', views.candidatura_entrada, name='candidatar_entrada'),
    path('candidatura/saida/<str:numero_edital>/', views.candidatura_saida, name='candidatar_saida'),
    path('editais/criar/', views.criar_edital, name='criar_edital'),
    path('editais/editar/<str:edital_id>/', views.criar_edital, name='editar_edital'),
    path('instituicao/registrar/', views.registrar_instituicao, name='registrar_instituicao'),
    path('convenio/criar/', views.criar_convenio, name='criar_convenio'),
    path('convenios/', views.listar_convenios, name='listar_convenios'),
    path('convenio/editar/<str:nome>/', views.editar_convenio, name='editar_convenio'),
    path('convenio/excluir/<str:nome>/', views.excluir_convenio, name='excluir_convenio'),
    path('candidatura/<int:id>/editar/', views.editar_candidatura, name='editar_candidatura'),
    path('candidatura/<int:id>/excluir/', views.excluir_candidatura, name='excluir_candidatura'),
    path('candidatura/<int:id>/mobilidade/', views.transformar_mobilidade, name='transformar_mobilidade'),
    path('candidaturas/revisar/', views.revisar_candidaturas, name='revisar_candidaturas'),
    path('mobilidades/revisar/', views.revisar_mobilidades, name='revisar_mobilidades'),
    path('mobilidade/<int:pk>/editar/', views.editar_mobilidade, name='editar_mobilidade'),
    path('mobilidade/<int:pk>/excluir/', views.excluir_mobilidade, name='excluir_mobilidade'),


]