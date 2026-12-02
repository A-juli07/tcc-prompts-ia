from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.db import transaction

from biblioteca.models import Perfil


class Command(BaseCommand):
    help = "Cria o usuário bibliotecário inicial (admin / admin123) se ainda não existir."

    def handle(self, *args, **options):
        username = "admin"
        senha = "admin123"

        with transaction.atomic():
            user, criado = User.objects.get_or_create(
                username=username,
                defaults={
                    "email": "admin@biblioteca.local",
                    "is_staff": True,
                    "is_superuser": True,
                },
            )

            if criado:
                user.set_password(senha)
                user.save()
                self.stdout.write(self.style.SUCCESS(f"Usuário '{username}' criado."))
            else:
                # Garante que o usuário existente tenha privilégios de bibliotecário.
                atualizado = False
                if not user.is_staff:
                    user.is_staff = True
                    atualizado = True
                if not user.is_superuser:
                    user.is_superuser = True
                    atualizado = True
                if atualizado:
                    user.save()
                    self.stdout.write(
                        self.style.SUCCESS(f"Usuário '{username}' atualizado com privilégios de bibliotecário.")
                    )
                else:
                    self.stdout.write(
                        self.style.WARNING(f"Usuário '{username}' já existia.")
                    )

            perfil, _ = Perfil.objects.get_or_create(usuario=user)
            if perfil.tipo != Perfil.BIBLIOTECARIO:
                perfil.tipo = Perfil.BIBLIOTECARIO
                perfil.save()
            self.stdout.write(self.style.SUCCESS("Perfil 'bibliotecário' garantido."))