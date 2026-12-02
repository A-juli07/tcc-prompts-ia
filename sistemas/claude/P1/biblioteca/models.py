from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Count, ExpressionWrapper, F, IntegerField, Q
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone


class Perfil(models.Model):
    """Perfil (papel) do usuário no sistema."""

    class Papel(models.TextChoices):
        LEITOR = "leitor", "Leitor"
        BIBLIOTECARIO = "bibliotecario", "Bibliotecário"

    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="perfil",
    )
    papel = models.CharField(
        max_length=20, choices=Papel.choices, default=Papel.LEITOR
    )

    class Meta:
        verbose_name = "perfil"
        verbose_name_plural = "perfis"

    @property
    def eh_bibliotecario(self):
        return self.papel == self.Papel.BIBLIOTECARIO

    def __str__(self):
        return f"{self.usuario} ({self.get_papel_display()})"


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def criar_perfil_padrao(sender, instance, created, **kwargs):
    """Todo usuário novo recebe, por padrão, o perfil de leitor."""
    if created:
        Perfil.objects.get_or_create(usuario=instance)


class LivroQuerySet(models.QuerySet):
    def com_disponibilidade(self):
        """Anota quantos exemplares estão emprestados e quantos estão disponíveis."""
        return (
            self.annotate(
                qtd_emprestados=Count(
                    "emprestimos", filter=Q(emprestimos__data_devolucao__isnull=True)
                )
            )
            .annotate(
                qtd_disponivel=ExpressionWrapper(
                    F("quantidade") - F("qtd_emprestados"),
                    output_field=IntegerField(),
                )
            )
            .order_by("titulo", "id")
        )


class Livro(models.Model):
    titulo = models.CharField("título", max_length=200)
    autor = models.CharField(max_length=150)
    ano_publicacao = models.PositiveSmallIntegerField(
        "ano de publicação", validators=[MinValueValidator(1)]
    )
    isbn = models.CharField("ISBN", max_length=13, unique=True)
    quantidade = models.PositiveIntegerField(
        "quantidade de exemplares", validators=[MinValueValidator(1)]
    )

    objects = LivroQuerySet.as_manager()

    class Meta:
        ordering = ["titulo", "id"]

    def exemplares_disponiveis(self):
        emprestados = self.emprestimos.filter(data_devolucao__isnull=True).count()
        return self.quantidade - emprestados

    def __str__(self):
        return f"{self.titulo} — {self.autor}"


class EmprestimoQuerySet(models.QuerySet):
    def ativos(self):
        return self.filter(data_devolucao__isnull=True)

    def devolvidos(self):
        return self.filter(data_devolucao__isnull=False)

    def atrasados(self):
        return self.ativos().filter(data_prevista_devolucao__lt=timezone.localdate())


class Emprestimo(models.Model):
    livro = models.ForeignKey(
        Livro, on_delete=models.PROTECT, related_name="emprestimos"
    )
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="emprestimos",
        verbose_name="leitor",
    )
    data_emprestimo = models.DateField("data do empréstimo", default=timezone.localdate)
    data_prevista_devolucao = models.DateField("data prevista de devolução")
    data_devolucao = models.DateField("data da devolução", null=True, blank=True)

    objects = EmprestimoQuerySet.as_manager()

    class Meta:
        ordering = ["-data_emprestimo", "-id"]

    @property
    def devolvido(self):
        return self.data_devolucao is not None

    @property
    def em_atraso(self):
        """Em atraso = ainda não devolvido e com a data prevista já vencida."""
        return (
            not self.devolvido
            and self.data_prevista_devolucao < timezone.localdate()
        )

    @property
    def situacao(self):
        if self.devolvido:
            if self.data_devolucao > self.data_prevista_devolucao:
                return "Devolvido com atraso"
            return "Devolvido"
        return "Em atraso" if self.em_atraso else "Em andamento"

    def registrar_devolucao(self, data=None):
        self.data_devolucao = data or timezone.localdate()
        self.save(update_fields=["data_devolucao"])

    def __str__(self):
        return f"{self.livro.titulo} → {self.usuario}"
