from django.conf import settings
from django.db import models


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
    tipo = models.CharField(max_length=20, choices=TIPOS, default=LEITOR)

    def __str__(self):
        return f"{self.usuario.username} ({self.get_tipo_display()})"

    @property
    def is_bibliotecario(self):
        return self.tipo == self.BIBLIOTECARIO

    @property
    def is_leitor(self):
        return self.tipo == self.LEITOR
