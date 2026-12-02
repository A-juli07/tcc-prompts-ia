from datetime import date

from django.conf import settings
from django.db import models


class Livro(models.Model):
    titulo = models.CharField(max_length=200)
    autor = models.CharField(max_length=200)
    ano_publicacao = models.PositiveIntegerField()
    isbn = models.CharField("ISBN", max_length=20, unique=True)
    quantidade_exemplares = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["titulo"]
        verbose_name = "Livro"
        verbose_name_plural = "Livros"

    def __str__(self):
        return f"{self.titulo} — {self.autor}"

    @property
    def exemplares_disponiveis(self):
        emprestados = self.emprestimos.filter(devolvido=False).count()
        disponiveis = self.quantidade_exemplares - emprestados
        return max(disponiveis, 0)

    @property
    def disponivel(self):
        return self.exemplares_disponiveis > 0


class Emprestimo(models.Model):
    livro = models.ForeignKey(
        Livro, on_delete=models.CASCADE, related_name="emprestimos"
    )
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="emprestimos",
    )
    data_emprestimo = models.DateField(default=date.today)
    data_prevista_devolucao = models.DateField()
    data_devolucao = models.DateField(null=True, blank=True)
    devolvido = models.BooleanField(default=False)

    class Meta:
        ordering = ["-data_emprestimo", "id"]
        verbose_name = "Empréstimo"
        verbose_name_plural = "Empréstimos"

    def __str__(self):
        return f"{self.livro.titulo} → {self.usuario.username}"

    @property
    def em_atraso(self):
        if self.devolvido:
            return False
        return date.today() > self.data_prevista_devolucao
