from django.conf import settings
from django.db import models
from django.utils import timezone


class Perfil(models.Model):
    BIBLIOTECARIO = "bibliotecario"
    LEITOR = "leitor"
    TIPOS = [
        (BIBLIOTECARIO, "Bibliotecário"),
        (LEITOR, "Leitor"),
    ]

    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="perfil",
    )
    tipo = models.CharField(max_length=20, choices=TIPOS, default=LEITOR)

    def __str__(self):
        return f"{self.usuario.username} ({self.get_tipo_display()})"

    @property
    def is_bibliotecario(self):
        return self.tipo == self.BIBLIOTECARIO

    @property
    def is_leitor(self):
        return self.tipo == self.LEITOR


class Livro(models.Model):
    titulo = models.CharField(max_length=200)
    autor = models.CharField(max_length=150)
    ano_publicacao = models.PositiveIntegerField()
    isbn = models.CharField("ISBN", max_length=20, unique=True)
    quantidade_exemplares = models.PositiveIntegerField(default=1)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["titulo"]

    def __str__(self):
        return f"{self.titulo} — {self.autor}"

    @property
    def exemplares_disponiveis(self):
        emprestados = self.emprestimos.filter(data_devolucao__isnull=True).count()
        return max(self.quantidade_exemplares - emprestados, 0)


class Emprestimo(models.Model):
    livro = models.ForeignKey(Livro, on_delete=models.CASCADE, related_name="emprestimos")
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="emprestimos",
    )
    data_emprestimo = models.DateField(default=timezone.localdate)
    data_prevista_devolucao = models.DateField()
    data_devolucao = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["-data_emprestimo", "-id"]

    def __str__(self):
        return f"{self.livro.titulo} → {self.usuario.username}"

    @property
    def em_atraso(self):
        if self.data_devolucao is not None:
            return False
        return timezone.localdate() > self.data_prevista_devolucao

    @property
    def devolvido(self):
        return self.data_devolucao is not None
