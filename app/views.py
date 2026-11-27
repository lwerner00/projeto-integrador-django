from django.shortcuts import render
from django.http import JsonResponse
from django.utils import timezone
from datetime import datetime
from .models import Cliente, Agendamento


def home(request):
    return render(request, 'home.html')


def login(request):
    return render(request, 'login.html')


def minha_conta(request):
    return render(request, 'minha_conta.html')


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

        data_agendamento = datetime.strptime(
            data, '%Y-%m-%d'
        ).date()

        horario_agendamento = datetime.strptime(
            horario, '%H:%M'
        ).time()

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

        # Salva o agendamento
        Agendamento.objects.create(
            servico=servico,
            barbeiro=barbeiro,
            data=data_agendamento,
            horario=horario_agendamento
        )

        return render(request, 'agendar.html', {
            'mensagem': 'Agendamento realizado com sucesso!'
        })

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