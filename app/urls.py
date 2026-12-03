
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('criar_conta/', views.criar_conta, name='criar_conta'),
    path('login/', views.login, name='login'),
    path('agendar/', views.agendar, name='agendar'),
    path('minha_conta/', views.minha_conta, name='minha_conta'),
    path('horarios_ocupados/', views.horarios_ocupados, name='horarios_ocupados'),
    path('sair/', views.sair, name='sair'),
    path('cancelar_corte/<int:agendamento_id>/', views.cancelar_corte, name='cancelar_corte'),
    path('barbeiroadmin/', views.barbeiro_admin, name='barbeiro_admin'),
    path('cadastrar-barbeiro/', views.cadastrar_barbeiro, name='cadastrar_barbeiro'),
    path('reagendar/<int:agendamento_id>/', views.reagendar, name='reagendar_corte'),
]
