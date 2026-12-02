
from django.conf import settings
from django.db import models
from django.db.models import F, Q
from django.utils import timezone
from django.contrib.auth.models import AbstractUser


class Usuario(AbstractUser):
    class Perfil(models.TextChoices):
        BIBLIOTECARIO = "BIBLIOTECARIO", "Bibliotecário"
        LEITOR = "LEITOR", "Leitor"

    role = models.CharField(
        "Perfil",
        max_length=20,
        choices=Perfil.choices,
        default=Perfil.LEITOR,
    )

    @property
    def is_bibliotecario(self):
        return self.role == self.Perfil.BIBLIOTECARIO

    def __str__(self):
        return self.username


class Livro(models.Model):
    titulo = models.CharField("Título", max_length=200)
    autor = models.CharField("Autor", max_length=150)
    ano_publicacao = models.PositiveIntegerField("Ano de publicação")
    isbn = models.CharField("ISBN", max_length=20, unique=True)
    quantidade = models.PositiveIntegerField("Quantidade de exemplares")

    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["titulo"]
        constraints = [
            models.CheckConstraint(
                condition=Q(quantidade__gte=0),
                name="livro_quantidade_nao_negativa",
            ),
        ]

    @property
    def quantidade_emprestada(self):
        return self.emprestimos.filter(data_devolucao__isnull=True).count()

    @property
    def disponiveis(self):
        return max(0, self.quantidade - self.quantidade_emprestada)

    @property
    def disponivel(self):
        return self.disponiveis > 0

    def __str__(self):
        return f"{self.titulo} — {self.autor}"


class Emprestimo(models.Model):
    livro = models.ForeignKey(
        Livro,
        on_delete=models.PROTECT,
        related_name="emprestimos",
        verbose_name="Livro",
    )
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="emprestimos",
        verbose_name="Leitor",
    )
    data_emprestimo = models.DateField(
        "Data do empréstimo",
        default=timezone.localdate,
    )
    data_prevista_devolucao = models.DateField(
        "Data prevista de devolução",
    )
    data_devolucao = models.DateField(
        "Data da devolução",
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ["-data_emprestimo", "-id"]
        constraints = [
            models.CheckConstraint(
                condition=Q(
                    data_prevista_devolucao__gte=F("data_emprestimo")
                ),
                name="emprestimo_prazo_valido",
            ),
            models.CheckConstraint(
                condition=(
                    Q(data_devolucao__isnull=True)
                    | Q(data_devolucao__gte=F("data_emprestimo"))
                ),
                name="emprestimo_devolucao_valida",
            ),
        ]

    @property
    def devolvido(self):
        return self.data_devolucao is not None

    @property
    def atrasado(self):
        return (
            not self.devolvido
            and self.data_prevista_devolucao < timezone.localdate()
        )

    def __str__(self):
        return f"{self.livro.titulo} — {self.usuario.username}"
