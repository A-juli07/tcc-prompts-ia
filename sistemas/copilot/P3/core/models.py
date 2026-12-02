from django.contrib.auth import get_user_model
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone

User = get_user_model()


class Profile(models.Model):
    class Role(models.TextChoices):
        BIBLIOTECARIO = "BIBLIOTECARIO", "Bibliotecário"
        LEITOR = "LEITOR", "Leitor"

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.LEITOR,
    )

    @property
    def is_librarian(self):
        return self.role == self.Role.BIBLIOTECARIO

    @property
    def is_reader(self):
        return self.role == self.Role.LEITOR

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"


@receiver(post_save, sender=User)
def criar_perfil_usuario(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance, role=Profile.Role.LEITOR)
    elif not hasattr(instance, "profile"):
        Profile.objects.create(user=instance, role=Profile.Role.LEITOR)


class Livro(models.Model):
    titulo = models.CharField(max_length=200, verbose_name="Título")
    autor = models.CharField(max_length=200, verbose_name="Autor")
    ano_publicacao = models.PositiveIntegerField(verbose_name="Ano de publicação")
    isbn = models.CharField(max_length=13, unique=True, verbose_name="ISBN")
    quantidade_exemplares = models.PositiveIntegerField(default=1, verbose_name="Quantidade de exemplares")

    class Meta:
        ordering = ["titulo"]

    def __str__(self):
        return f"{self.titulo} - {self.autor}"

    @property
    def exemplares_disponiveis(self):
        emprestimos_ativos = self.emprestimos.filter(data_devolucao__isnull=True).count()
        return self.quantidade_exemplares - emprestimos_ativos

    @property
    def disponivel(self):
        return self.exemplares_disponiveis > 0

    @property
    def esta_em_atraso(self):
        return any(
            emprestimo.atrasado for emprestimo in self.emprestimos.filter(data_devolucao__isnull=True)
        )


class Emprestimo(models.Model):
    livro = models.ForeignKey(Livro, on_delete=models.CASCADE, related_name="emprestimos", verbose_name="Livro")
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name="emprestimos", verbose_name="Usuário")
    data_emprestimo = models.DateField(default=timezone.localdate, verbose_name="Data do empréstimo")
    data_prevista_devolucao = models.DateField(verbose_name="Data prevista de devolução")
    data_devolucao = models.DateField(null=True, blank=True, verbose_name="Data de devolução")

    class Meta:
        ordering = ["-data_emprestimo"]

    def __str__(self):
        return f"{self.usuario.username} - {self.livro.titulo}"

    @property
    def atrasado(self):
        if self.data_devolucao is not None:
            return False
        return timezone.localdate() > self.data_prevista_devolucao

    @property
    def status(self):
        if self.data_devolucao is not None:
            return "Devolvido"
        if self.atrasado:
            return "Em atraso"
        return "Em andamento"
