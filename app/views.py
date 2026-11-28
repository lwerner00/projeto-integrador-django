from django.shortcuts import render

from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, get_user_model
from django.db import transaction
from .models import Cliente

User = get_user_model()

def home(request):
    return render(request, 'home.html')

def criar_conta(request):
    if request.method == 'POST':
        nome = request.POST.get('nome')
        sobrenome = request.POST.get('sobrenome')
        cpf = request.POST.get('cpf', '').replace('.', '').replace('-', '').strip()
        senha = request.POST.get('senha')

        if len(cpf) != 11 or not cpf.isdigit():
            messages.error(request, 'O CPF deve conter exatamente 11 números.')
            return render(request, 'criar_conta.html')

        if Cliente.objects.filter(cpf=cpf).exists() or User.objects.filter(username=cpf).exists():
            messages.error(request, 'Já existe uma conta cadastrada com esse CPF.')
            return render(request, 'criar_conta.html')

        try:
            with transaction.atomic():
                usuario = User.objects.create_user(
                    username=cpf,
                    password=senha,
                    first_name=nome,
                    last_name=sobrenome
                )

                Cliente.objects.create(
                    nome=nome,
                    sobrenome=sobrenome,
                    cpf=cpf,
                    user=usuario
                )

            login(request, usuario)

            messages.success(request, 'Conta criada com sucesso!')
            return redirect('agendar')

        except Exception as e:
            messages.error(request, 'Ocorreu um erro ao criar sua conta. Tente novamente.')

    return render(request, 'criar_conta.html')

def login(request):
    if request.method == 'POST':
        cpf = request.POST.get('cpf', '').replace('.', '').replace('-', '').strip()
        senha = request.POST.get('senha')

        usuario = authenticate(request, username=cpf, password=senha)

        if usuario is not None:
            login(request, usuario)
            return redirect('agendar')
        else:
            messages.error(request, 'CPF ou senha inválidos.')

    return render(request, 'login.html')

def minha_conta(request):
    return render(request, 'minha_conta.html')

def agendar(request):
    return render(request, 'agendar.html')