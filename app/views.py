from datetime import datetime
from django.db import transaction
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.utils import timezone
from django.contrib import messages
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required
from .models import Agendamento, Cliente
from django.shortcuts import render, redirect, get_object_or_404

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

            auth_login(request, usuario)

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
            auth_login(request, usuario)
            return redirect('agendar')
        else:
            messages.error(request, 'CPF ou senha inválidos.')

    return render(request, 'login.html')

@login_required
def minha_conta(request):
    hoje = timezone.localdate()
    agora = timezone.localtime().time()

    cliente = getattr(request.user, 'visitor_record', None)

    if cliente:
        proximos_agendamentos = Agendamento.objects.filter(
            cliente=cliente,
            cancelado=False
        ).filter(
            Q(data__gt=hoje) | Q(data=hoje, horario__gte=agora)
        ).order_by('data', 'horario')

        agendamentos_cancelados = Agendamento.objects.filter(
            cliente=cliente,
            cancelado=True
        ).order_by('-data', '-horario')
    else:
        proximos_agendamentos = Agendamento.objects.none()
        agendamentos_cancelados = Agendamento.objects.none()

    proximo_corte = proximos_agendamentos.first()

    return render(request, 'minha_conta.html', {
        'proximos_agendamentos': proximos_agendamentos,
        'proximo_corte': proximo_corte,
        'agendamentos_cancelados': agendamentos_cancelados,
    })


def sair(request):
    if request.method == 'POST':
        auth_logout(request)
    return redirect('home')


@login_required
def agendar(request):
    if request.method == 'POST':
        servico = request.POST.get('servico')
        barbeiro = request.POST.get('barbeiro')
        data = request.POST.get('data')
        horario = request.POST.get('horario')

        if not data or not horario or not barbeiro or not servico:
            return render(request, 'agendar.html', {
                'erro': 'Preencha todos os campos.'
            })

        cliente = getattr(request.user, 'visitor_record', None)
        if not cliente:
            return render(request, 'agendar.html', {
                'erro': 'Apenas clientes cadastrados podem realizar agendamentos.'
            })

        try:
            data_agendamento = datetime.strptime(data, '%Y-%m-%d').date()
            horario_agendamento = datetime.strptime(horario, '%H:%M').time()
        except ValueError:
            return render(request, 'agendar.html', {
                'erro': 'Data ou horário inválido.'
            })

        hoje = timezone.localdate()
        agora = timezone.localtime().time()

        if data_agendamento < hoje:
            return render(request, 'agendar.html', {
                'erro': 'Não é possível agendar em uma data passada.'
            })

        if data_agendamento == hoje and horario_agendamento <= agora:
            return render(request, 'agendar.html', {
                'erro': 'Não é possível agendar em um horário que já passou.'
            })

        ocupado = Agendamento.objects.filter(
            barbeiro=barbeiro,
            data=data_agendamento,
            horario=horario_agendamento
        ).exists()

        if ocupado:
            return render(request, 'agendar.html', {
                'erro': 'Esse barbeiro já possui um agendamento nesse horário.'
            })

        Agendamento.objects.create(
            cliente=cliente,
            servico=servico,
            barbeiro=barbeiro,
            data=data_agendamento,
            horario=horario_agendamento
        )

        messages.success(request, 'Agendamento realizado com sucesso!')
        return redirect('minha_conta')

    return render(request, 'agendar.html')


def horarios_ocupados(request):
    barbeiro = request.GET.get('barbeiro')
    data = request.GET.get('data')

    horarios = Agendamento.objects.filter(
        barbeiro=barbeiro,
        data=data
    ).values_list('horario', flat=True)

    return JsonResponse({
        'horarios': [
            horario.strftime('%H:%M')
            for horario in horarios
        ]
    })

@login_required
def cancelar_corte(request, agendamento_id):
    if request.method == 'POST':
        cliente = getattr(request.user, 'visitor_record', None)
        agendamento = get_object_or_404(Agendamento, id=agendamento_id, cliente=cliente)
        agendamento.cancelado = True
        agendamento.save()
        messages.success(request, 'Agendamento cancelado com sucesso!')

    return redirect('minha_conta')