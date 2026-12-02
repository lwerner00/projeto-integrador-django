from django.db import models
from django.conf import settings


class Cliente(models.Model):
    nome = models.CharField(max_length=100)
    sobrenome = models.CharField(max_length=100)
    cpf = models.CharField(
        max_length=11,
        unique=True,
        error_messages={
            'unique': 'Já existe um cliente com esse CPF cadastrado.'
        },
    )
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='visitor_record',
    )

    def _str_(self):
        return f'{self.nome} {self.sobrenome}'


class Barbeiro(models.Model):
    nome = models.CharField(max_length=100)
    sobrenome = models.CharField(max_length=100)
    cpf = models.CharField(
        max_length=11,
        unique=True,
        error_messages={
            'unique': 'Já existe um barbeiro com esse CPF cadastrado.'
        },
    )
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='admin_record',
    )

    def _str_(self):
        return f'{self.nome} {self.sobrenome}'


class Agendamento(models.Model):
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='agendamentos',
    )
    servico = models.CharField(max_length=50)
    barbeiro = models.CharField(max_length=100)
    data = models.DateField()
    horario = models.TimeField()
    cancelado = models.BooleanField(default=False)

    def _str_(self):
        return f'{self.servico} - {self.barbeiro} - {self.data}'