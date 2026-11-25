from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login, name='login'),
    path('agendar/', views.agendar, name='agendar'),
    path('minha_conta/', views.minha_conta, name='minha_conta'),
]