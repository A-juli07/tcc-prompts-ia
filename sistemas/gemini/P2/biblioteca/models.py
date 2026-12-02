from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Perfil(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    is_bibliotecario = models.BooleanField(default=False)

    def __str__(self):
        tipo = "Bibliotecário" if self.is_bibliotecario else "Leitor"
        return f"{tipo}: {self.user.username}"

class Livro(models.Model):
    titulo = models.CharField(max_length=200, verbose_name="Título")
    autor = models.CharField(max_length=200, verbose_name="Autor")
    ano_publicacao = models.IntegerField(verbose_name="Ano de Publicação")
    isbn = models.CharField(max_length=13, unique=True, verbose_name="ISBN")
    quantidade_exemplares = models.PositiveIntegerField(default=1, verbose_name="Quantidade de Exemplares")

    def exemplares_disponiveis(self):
        emprestados_ativos = self.emprestimo_set.filter(data_devolucao_real__isnull=True).count()
        return self.quantidade_exemplares - emprestados_ativos

    def __str__(self):
        return f"{self.titulo} - {self.autor}"

class Emprestimo(models.Model):
    livro = models.ForeignKey(Livro, on_delete=models.CASCADE, verbose_name="Livro")
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Usuário")
    data_emprestimo = models.DateField(default=timezone.now, verbose_name="Data do Empréstimo")
    data_prevista_devolucao = models.DateField(verbose_name="Data Prevista de Devolução")
    data_devolucao_real = models.DateField(null=True, blank=True, verbose_name="Data de Devolução Real")

    def is_atrasado(self):
        if not self.data_devolucao_real and timezone.now().date() > self.data_prevista_devolucao:
            return True
        return False

    def __str__(self):
        return f"Empréstimo: {self.livro.titulo} -> {self.usuario.username}"
