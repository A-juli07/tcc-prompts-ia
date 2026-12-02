import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "biblioteca_online.settings")

import django
from django.contrib.auth import get_user_model
from django.core.management import call_command, execute_from_command_line

django.setup()

from core.models import Profile

User = get_user_model()


def criar_usuario_bibliotecario_inicial():
    username = "bibliotecario"
    email = "bibliotecario@biblioteca.local"
    password = "Senha@123"

    usuario, created = User.objects.get_or_create(
        username=username,
        defaults={
            "email": email,
            "is_staff": True,
            "is_superuser": False,
        },
    )

    if created:
        usuario.set_password(password)
        usuario.email = email
        usuario.is_staff = True
        usuario.save()
    else:
        usuario.email = email
        usuario.is_staff = True
        usuario.set_password(password)
        usuario.save()

    perfil = getattr(usuario, "profile", None)
    if perfil is None:
        perfil = Profile.objects.create(user=usuario)

    perfil.role = Profile.Role.BIBLIOTECARIO
    perfil.save()

    print("\n" + "=" * 80)
    print("CREDENCIAIS DO BIBLIOTECÁRIO INICIAL")
    print(f"Usuário: {username}")
    print(f"Senha: {password}")
    print("=" * 80)
    print("Acesse: http://127.0.0.1:8000")
    print("")


def iniciar():
    call_command("migrate", verbosity=0)
    criar_usuario_bibliotecario_inicial()
    execute_from_command_line(["manage.py", "runserver", "127.0.0.1:8000"])


if __name__ == "__main__":
    iniciar()