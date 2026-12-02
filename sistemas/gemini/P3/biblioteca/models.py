from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class PerfilUsuario(models.Model):
    TIPO_CHOICES = (
        ('bibliotecario', 'Bibliotecário'),
        ('leitor', 'Leitor'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES, default='leitor')

    def __str__(self):
        return f"{self.user.username} - {self.get_tipo_display()}"

class Livro(models.Model):
    titulo = models.CharField(max_length=200)
    autor = models.CharField(max_length=200)
    ano_publicacao = models.IntegerField()
    isbn = models.CharField(max_length=13, unique=True)
    quantidade_exemplares = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.titulo} ({self.autor})"

class Emprestimo(models.Model):
    livro = models.ForeignKey(Livro, on_delete=models.CASCADE)
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    data_emprestimo = models.DateField(default=timezone.now)
    data_prevista_devolucao = models.DateField()
    data_devolucao = models.DateField(null=True, blank=True)

    @property
    def esta_atrasado(self):
        if not self.data_devolucao and timezone.now().date() > self.data_prevista_devolucao:
            return True
        return False

    def __str__(self):
        return f"{self.livro.titulo} - {self.usuario.username}"
