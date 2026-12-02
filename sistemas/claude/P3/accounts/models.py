from django.contrib.auth.models import AbstractUser
from django.db import models


class Usuario(AbstractUser):
    """Usuário do sistema, com perfil de bibliotecário ou leitor."""

    class Perfil(models.TextChoices):
        BIBLIOTECARIO = "bibliotecario", "Bibliotecário"
        LEITOR = "leitor", "Leitor"

    email = models.EmailField("e-mail", unique=True)
    perfil = models.CharField(
        "perfil",
        max_length=20,
        choices=Perfil.choices,
        default=Perfil.LEITOR,
    )

    @property
    def is_bibliotecario(self):
        return self.perfil == self.Perfil.BIBLIOTECARIO

    @property
    def is_leitor(self):
        return self.perfil == self.Perfil.LEITOR

    def __str__(self):
        return self.get_full_name() or self.username
