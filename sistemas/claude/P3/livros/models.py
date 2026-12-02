from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Count, F, Q
from django.utils import timezone


class LivroQuerySet(models.QuerySet):
    def com_disponibilidade(self):
        """Anota `qtd_ativos` (emprestados) e `qtd_disponivel` em cada livro."""
        return self.annotate(
            qtd_ativos=Count(
                "emprestimos", filter=Q(emprestimos__data_devolucao__isnull=True)
            )
        ).annotate(qtd_disponivel=F("quantidade") - F("qtd_ativos"))


class Livro(models.Model):
    titulo = models.CharField("título", max_length=200)
    autor = models.CharField("autor", max_length=200)
    ano_publicacao = models.PositiveSmallIntegerField("ano de publicação")
    isbn = models.CharField("ISBN", max_length=20, unique=True)
    quantidade = models.PositiveIntegerField(
        "quantidade de exemplares",
        default=1,
        validators=[MinValueValidator(1)],
    )

    objects = LivroQuerySet.as_manager()

    class Meta:
        ordering = ["titulo"]
        verbose_name = "livro"
        verbose_name_plural = "livros"

    def __str__(self):
        return f"{self.titulo} — {self.autor}"

    def emprestimos_ativos(self):
        return self.emprestimos.filter(data_devolucao__isnull=True).count()

    @property
    def disponiveis(self):
        return max(self.quantidade - self.emprestimos_ativos(), 0)


class Emprestimo(models.Model):
    livro = models.ForeignKey(
        Livro,
        on_delete=models.CASCADE,
        related_name="emprestimos",
        verbose_name="livro",
    )
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="emprestimos",
        verbose_name="leitor",
    )
    data_emprestimo = models.DateField("data do empréstimo", default=timezone.localdate)
    data_prevista_devolucao = models.DateField("data prevista de devolução")
    data_devolucao = models.DateField("data da devolução", null=True, blank=True)

    class Meta:
        ordering = ["-data_emprestimo", "-pk"]
        verbose_name = "empréstimo"
        verbose_name_plural = "empréstimos"

    def __str__(self):
        return f"{self.livro.titulo} → {self.usuario}"

    @property
    def ativo(self):
        return self.data_devolucao is None

    @property
    def em_atraso(self):
        return self.ativo and self.data_prevista_devolucao < timezone.localdate()

    @property
    def dias_atraso(self):
        if not self.em_atraso:
            return 0
        return (timezone.localdate() - self.data_prevista_devolucao).days
