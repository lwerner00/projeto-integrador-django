from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('criar_conta/', views.criar_conta, name='criar_conta'),
    path('login/', views.login, name='login'),
    path('agendar/', views.agendar, name='agendar'),
    path('minha_conta/', views.minha_conta, name='minha_conta'),
]