from django.contrib.auth import get_user_model
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Perfil


@receiver(post_save, sender=get_user_model())
def criar_perfil_do_usuario(sender, instance, created, **kwargs):
    """Todo usuário novo recebe o perfil de leitor (superusuários, bibliotecário)."""
    if created:
        tipo = Perfil.BIBLIOTECARIO if instance.is_superuser else Perfil.LEITOR
        Perfil.objects.get_or_create(usuario=instance, defaults={"tipo": tipo})
