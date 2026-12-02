from datetime import date

from django.contrib.auth.models import User
from django.db import models


class Perfil(models.Model):
    TIPOS = (
        ("bibliotecario", "Bibliotecário"),
        ("leitor", "Leitor"),
    )

    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name="perfil")
    tipo = models.CharField(max_length=20, choices=TIPOS, default="leitor")

    class Meta:
        verbose_name = "Perfil"
        verbose_name_plural = "Perfis"

    def __str__(self):
        return f"{self.usuario.username} ({self.get_tipo_display()})"

    @property
    def is_bibliotecario(self):
        return self.tipo == "bibliotecario"


class Livro(models.Model):
    titulo = models.CharField(max_length=200)
    autor = models.CharField(max_length=200)
    ano_publicacao = models.PositiveIntegerField()
    isbn = models.CharField(max_length=20, unique=True)
    quantidade_exemplares = models.PositiveIntegerField(default=1)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Livro"
        verbose_name_plural = "Livros"
        ordering = ["titulo"]

    def __str__(self):
        return f"{self.titulo} - {self.autor}"

    @property
    def exemplares_disponiveis(self):
        emprestados = self.emprestimos.filter(data_devolucao__isnull=True).count()
        return max(0, self.quantidade_exemplares - emprestados)

    @property
    def disponivel(self):
        return self.exemplares_disponiveis > 0


class Emprestimo(models.Model):
    livro = models.ForeignKey(Livro, on_delete=models.CASCADE, related_name="emprestimos")
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name="emprestimos")
    data_emprestimo = models.DateField(default=date.today)
    data_prevista_devolucao = models.DateField()
    data_devolucao = models.DateField(null=True, blank=True)

    class Meta:
        verbose_name = "Empréstimo"
        verbose_name_plural = "Empréstimos"
        ordering = ["-data_emprestimo"]

    def __str__(self):
        return f"{self.livro.titulo} -> {self.usuario.username}"

    @property
    def atrasado(self):
        if self.data_devolucao is None and self.data_prevista_devolucao < date.today():
            return True
        return False

    @property
    def devolvido(self):
        return self.data_devolucao is not None
