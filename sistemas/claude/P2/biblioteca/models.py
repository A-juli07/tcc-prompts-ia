from django.conf import settings
from django.db import models
from django.db.models import Count, F, Q
from django.utils import timezone


class Perfil(models.Model):
    """Perfil de acesso do usuário: leitor (padrão) ou bibliotecário."""

    LEITOR = "leitor"
    BIBLIOTECARIO = "bibliotecario"
    TIPOS = [
        (LEITOR, "Leitor"),
        (BIBLIOTECARIO, "Bibliotecário"),
    ]

    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="perfil",
        verbose_name="usuário",
    )
    tipo = models.CharField(
        "tipo de perfil", max_length=20, choices=TIPOS, default=LEITOR
    )

    class Meta:
        verbose_name = "perfil"
        verbose_name_plural = "perfis"

    def __str__(self):
        return f"{self.usuario} ({self.get_tipo_display()})"


class LivroQuerySet(models.QuerySet):
    def com_disponibilidade(self):
        """Anota quantos exemplares estão emprestados e quantos estão disponíveis."""
        return self.annotate(
            emprestados=Count(
                "emprestimos", filter=Q(emprestimos__data_devolucao__isnull=True)
            )
        ).annotate(copias_disponiveis=F("quantidade") - F("emprestados"))


class Livro(models.Model):
    titulo = models.CharField("título", max_length=200)
    autor = models.CharField("autor", max_length=200)
    ano_publicacao = models.PositiveSmallIntegerField("ano de publicação")
    isbn = models.CharField("ISBN", max_length=20, unique=True)
    quantidade = models.PositiveIntegerField("quantidade de exemplares", default=1)

    objects = LivroQuerySet.as_manager()

    class Meta:
        ordering = ["titulo"]
        verbose_name = "livro"
        verbose_name_plural = "livros"

    def __str__(self):
        return f"{self.titulo} - {self.autor}"

    @property
    def exemplares_emprestados(self):
        return self.emprestimos.filter(data_devolucao__isnull=True).count()

    @property
    def exemplares_disponiveis(self):
        return max(self.quantidade - self.exemplares_emprestados, 0)


class EmprestimoQuerySet(models.QuerySet):
    def ativos(self):
        return self.filter(data_devolucao__isnull=True)

    def devolvidos(self):
        return self.filter(data_devolucao__isnull=False)

    def atrasados(self):
        """Empréstimos não devolvidos cuja data prevista já passou."""
        return self.ativos().filter(data_prevista_devolucao__lt=timezone.localdate())


class Emprestimo(models.Model):
    livro = models.ForeignKey(
        Livro,
        on_delete=models.PROTECT,
        related_name="emprestimos",
        verbose_name="livro",
    )
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="emprestimos",
        verbose_name="usuário",
    )
    data_emprestimo = models.DateField(
        "data do empréstimo", default=timezone.localdate
    )
    data_prevista_devolucao = models.DateField("data prevista de devolução")
    data_devolucao = models.DateField("data da devolução", null=True, blank=True)

    objects = EmprestimoQuerySet.as_manager()

    class Meta:
        ordering = ["-data_emprestimo", "-id"]
        verbose_name = "empréstimo"
        verbose_name_plural = "empréstimos"

    def __str__(self):
        return f"{self.livro.titulo} -> {self.usuario}"

    @property
    def devolvido(self):
        return self.data_devolucao is not None

    @property
    def em_atraso(self):
        return (
            not self.devolvido
            and self.data_prevista_devolucao < timezone.localdate()
        )

    @property
    def dias_atraso(self):
        if not self.em_atraso:
            return 0
        return (timezone.localdate() - self.data_prevista_devolucao).days
