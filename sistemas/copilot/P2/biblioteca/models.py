from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class Usuario(AbstractUser):
    ROLE_CHOICES = (
        ("BIBLIOTECARIO", "Bibliotecário"),
        ("LEITOR", "Leitor"),
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default="LEITOR",
        verbose_name="perfil"
    )

    @property
    def is_librarian(self):
        return self.role == "BIBLIOTECARIO"

    def __str__(self):
        return self.username


class Livro(models.Model):
    titulo = models.CharField(max_length=200, verbose_name="título")
    autor = models.CharField(max_length=200, verbose_name="autor")
    ano_publicacao = models.PositiveIntegerField(verbose_name="ano de publicação")
    isbn = models.CharField(max_length=13, unique=True, verbose_name="ISBN")
    quantidade = models.PositiveIntegerField(default=1, verbose_name="quantidade de exemplares")

    class Meta:
        ordering = ["titulo"]

    @property
    def exemplares_disponiveis(self):
        emprestimos_ativos = Emprestimo.objects.filter(
            livro=self,
            data_devolucao__isnull=True
        ).count()
        return max(self.quantidade - emprestimos_ativos, 0)

    @property
    def esta_disponivel(self):
        return self.exemplares_disponiveis > 0

    def __str__(self):
        return f"{self.titulo} - {self.autor}"

    def clean(self):
        if self.quantidade <= 0:
            raise ValueError("A quantidade de exemplares deve ser maior que zero.")


class Emprestimo(models.Model):
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="emprestimos",
        verbose_name="usuário"
    )
    livro = models.ForeignKey(
        Livro,
        on_delete=models.CASCADE,
        related_name="emprestimos",
        verbose_name="livro"
    )
    data_emprestimo = models.DateField(default=timezone.now, verbose_name="data do empréstimo")
    data_prevista_devolucao = models.DateField(verbose_name="data prevista de devolução")
    data_devolucao = models.DateField(null=True, blank=True, verbose_name="data de devolução")

    class Meta:
        ordering = ["-data_emprestimo"]

    @property
    def atrasado(self):
        if self.data_devolucao is not None:
            return False
        return self.data_prevista_devolucao < timezone.now().date()

    @property
    def status(self):
        if self.data_devolucao is not None:
            return "Devolvido"
        if self.atrasado:
            return "Em atraso"
        return "Em andamento"

    def __str__(self):
        return f"{self.usuario.username} -> {self.livro.titulo}"
