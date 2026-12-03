
from datetime import datetime

from django.db import transaction
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.contrib import messages
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required, user_passes_test

from .models import Agendamento, Cliente, Barbeiro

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

        except Exception:
            messages.error(request, 'Ocorreu um erro ao criar sua conta. Tente novamente.')

    return render(request, 'criar_conta.html')


def login(request):
    if request.method == 'POST':
        cpf = request.POST.get('cpf', '').replace('.', '').replace('-', '').strip()
        senha = request.POST.get('senha')

        usuario = authenticate(request, username=cpf, password=senha)

        if usuario is not None:
            auth_login(request, usuario)
            return redirect('home')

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
    cliente = getattr(request.user, 'visitor_record', None)

    if not cliente:
        messages.error(request, 'Apenas clientes cadastrados podem realizar agendamentos.')
        return redirect('home')

    barbeiros = Barbeiro.objects.all().order_by('nome', 'sobrenome')

    if request.method == 'POST':
        servico = request.POST.get('servico')
        barbeiro = request.POST.get('barbeiro')
        data = request.POST.get('data')
        horario = request.POST.get('horario')

        contexto = {'barbeiros': barbeiros}

        if not data or not horario or not barbeiro or not servico:
            contexto['erro'] = 'Preencha todos os campos.'
            return render(request, 'agendar.html', contexto)

        try:
            data_agendamento = datetime.strptime(data, '%Y-%m-%d').date()
            horario_agendamento = datetime.strptime(horario, '%H:%M').time()
        except ValueError:
            contexto['erro'] = 'Data ou horário inválido.'
            return render(request, 'agendar.html', contexto)

        hoje = timezone.localdate()
        agora = timezone.localtime().time()

        if data_agendamento < hoje:
            contexto['erro'] = 'Não é possível agendar em uma data passada.'
            return render(request, 'agendar.html', contexto)

        if data_agendamento == hoje and horario_agendamento <= agora:
            contexto['erro'] = 'Não é possível agendar em um horário que já passou.'
            return render(request, 'agendar.html', contexto)

        barbeiro_existe = barbeiros.filter(
            nome=barbeiro.split(' ', 1)[0],
            sobrenome=barbeiro.split(' ', 1)[1] if ' ' in barbeiro else ''
        ).exists()

        if not barbeiro_existe:
            contexto['erro'] = 'Selecione um barbeiro válido.'
            return render(request, 'agendar.html', contexto)

        ocupado = Agendamento.objects.filter(
            barbeiro=barbeiro,
            data=data_agendamento,
            horario=horario_agendamento,
            cancelado=False
        ).exists()

        if ocupado:
            contexto['erro'] = 'Esse barbeiro já possui um agendamento nesse horário.'
            return render(request, 'agendar.html', contexto)

        Agendamento.objects.create(
            cliente=cliente,
            servico=servico,
            barbeiro=barbeiro,
            data=data_agendamento,
            horario=horario_agendamento
        )

        messages.success(request, 'Agendamento realizado com sucesso!')
        return redirect('minha_conta')

    return render(request, 'agendar.html', {
        'barbeiros': barbeiros
    })



def horarios_ocupados(request):
    barbeiro = request.GET.get('barbeiro')
    data = request.GET.get('data')

    horarios = Agendamento.objects.filter(
        barbeiro=barbeiro,
        data=data,
        cancelado=False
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

        if not cliente:
            return redirect('home')

        agendamento = get_object_or_404(
            Agendamento,
            id=agendamento_id,
            cliente=cliente
        )

        agendamento.cancelado = True
        agendamento.save()

        messages.success(request, 'Agendamento cancelado com sucesso!')

    return redirect('minha_conta')


@login_required
@user_passes_test(lambda user: user.is_superuser)
def barbeiro_admin(request):
    barbeiros = Barbeiro.objects.all().order_by('nome', 'sobrenome')

    agendamentos = Agendamento.objects.select_related(
        'cliente'
    ).order_by('-data', '-horario')

    return render(request, 'barbeiroadmin.html', {
        'barbeiros': barbeiros,
        'agendamentos': agendamentos
    })


@login_required
@user_passes_test(lambda user: user.is_superuser)
def cadastrar_barbeiro(request):
    if request.method == 'POST':
        nome = request.POST.get('nome', '').strip()
        sobrenome = request.POST.get('sobrenome', '').strip()
        cpf = request.POST.get('cpf', '').replace('.', '').replace('-', '').strip()
        senha = request.POST.get('senha', '')

        if not nome or not sobrenome or not senha or len(cpf) != 11 or not cpf.isdigit():
            messages.error(request, 'Preencha todos os campos corretamente.')
            return redirect('cadastrar_barbeiro')

        if Barbeiro.objects.filter(cpf=cpf).exists() or User.objects.filter(username=cpf).exists():
            messages.error(request, 'Já existe um cadastro com esse CPF.')
            return redirect('cadastrar_barbeiro')

        try:
            with transaction.atomic():
                usuario = User.objects.create_user(
                    username=cpf,
                    password=senha,
                    first_name=nome,
                    last_name=sobrenome
                )

                Barbeiro.objects.create(
                    nome=nome,
                    sobrenome=sobrenome,
                    cpf=cpf,
                    user=usuario
                )

            messages.success(request, 'Barbeiro cadastrado com sucesso!')
            return redirect('barbeiro_admin')

        except Exception:
            messages.error(request, 'Erro ao cadastrar barbeiro.')
            return redirect('cadastrar_barbeiro')

    return render(request, 'cadastrar_barbeiro.html')


def reagendar(request, agendamento_id):
    agendamento = get_object_or_404(Agendamento, id=agendamento_id)

    if request.method == 'POST':
        nova_data = request.POST.get('data')
        novo_horario = request.POST.get('horario')

        if not nova_data or not novo_horario:
            return render(request, 'reagendar.html', {
                'agendamento': agendamento,
                'erro': 'Preencha a nova data e o novo horário.'
            })

       
        horario_ocupado = Agendamento.objects.filter(
            barbeiro=agendamento.barbeiro,
            data=nova_data,
            horario=novo_horario,
            cancelado=False
        ).exclude(id=agendamento.id).exists()

        if horario_ocupado:
            return render(request, 'reagendar.html', {
                'agendamento': agendamento,
                'erro': 'Este horário já está ocupado para este barbeiro.'
            })

        agendamento.data = nova_data
        agendamento.horario = novo_horario
        agendamento.save()

        return redirect('barbeiro_admin')

    return render(request, 'reagendar.html', {'agendamento': agendamento})