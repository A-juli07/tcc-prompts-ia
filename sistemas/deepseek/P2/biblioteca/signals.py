from django.conf import settings
from django.db import OperationalError, ProgrammingError
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Perfil


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def criar_perfil(sender, instance, created, **kwargs):
    """
    Cria automaticamente um perfil de LEITOR para novos usuários.
    - Se o usuário for superusuário/staff, cria como BIBLIOTECARIO
      (o comando criar_bibliotecario também garante isso).
    - Protegido contra ausência da tabela (ex.: durante migrate inicial).
    """
    if not created:
        return

    tipo_padrao = (
        Perfil.BIBLIOTECARIO
        if (instance.is_superuser or instance.is_staff)
        else Perfil.LEITOR
    )

    try:
        Perfil.objects.get_or_create(usuario=instance, defaults={"tipo": tipo_padrao})
    except (OperationalError, ProgrammingError):
        # A tabela biblioteca_perfil ainda não existe (rodando migrate).
        # O comando criar_bibliotecario criará o perfil depois das migrações.
        pass