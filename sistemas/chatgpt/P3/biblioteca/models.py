from django.conf import settings
from django.db import models
from django.utils import timezone

class Perfil(models.Model):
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
    )
    tipo = models.CharField(
        max_length=20,
        choices=TIPOS,
        default=LEITOR,
    )

    def __str__(self):
        return f"{self.usuario.username} - {self.get_tipo_display()}"

class Livro(models.Model):
    titulo = models.CharField(max_length=200)
    autor = models.CharField(max_length=150)
    ano_publicacao = models.PositiveIntegerField()
    isbn = models.CharField(max_length=20, unique=True)
    quantidade = models.PositiveIntegerField(default=1)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["titulo"]

    def __str__(self):
        return f"{self.titulo} - {self.autor}"

    @property
    def emprestados(self):
        return self.emprestimos.filter(data_devolucao__isnull=True).count()

    @property
    def disponiveis(self):
        return max(0, self.quantidade - self.emprestados)

class Emprestimo(models.Model):
    livro = models.ForeignKey(
        Livro,
        on_delete=models.PROTECT,
        related_name="emprestimos",
    )
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="emprestimos",
    )
    data_emprestimo = models.DateField(default=timezone.localdate)
    data_prevista_devolucao = models.DateField()
    data_devolucao = models.DateField(
        null=True,
        blank=True,
    )
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["data_prevista_devolucao", "-data_emprestimo"]
        verbose_name = "Empréstimo"
        verbose_name_plural = "Empréstimos"

    def __str__(self):
        return f"{self.livro.titulo} - {self.usuario.username}"

    @property
    def devolvido(self):
        return self.data_devolucao is not None

    @property
    def em_atraso(self):
        return (
            not self.devolvido
            and self.data_prevista_devolucao < timezone.localdate()
        )
