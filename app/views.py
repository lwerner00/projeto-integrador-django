from django.shortcuts import render


from .models import Cliente

def home(request):
    return render(request, 'home.html')

def login(request):
    return render(request, 'login.html')

def minha_conta(request):
    return render(request, 'minha_conta.html')

def agendar(request):
    return render(request, 'agendar.html')