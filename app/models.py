from django.db import models
from django.conf import settings

class Cliente(models.Model):
    nome = models.CharField(max_length=100)
    sobrenome = models.CharField(max_length=100)
    cpf = models.CharField(max_length=11, unique=True, error_messages={
        'unique': 'Já existe um visitante com esse CPF cadastrado.'
    })
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='visitor_record',
    )


class Barbeiro(models.Model):
    nome = models.CharField(max_length=100)
    sobrenome = models.CharField(max_length=100)
    cpf = models.CharField(max_length=11, unique=True, error_messages={
            'unique': 'Já existe um visitante com esse CPF cadastrado.'
    })
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='admin_record',
    )

    def __str__(self):
        return f'{self.first_name} {self.last_name}'

class Agendamento(models.Model):

    servico = models.CharField(max_length=50)
    barbeiro = models.CharField(max_length=100)
    data = models.DateField()
    horario = models.TimeField()

    def __str__(self):
        return f'{self.servico} - {self.barbeiro} - {self.data}'