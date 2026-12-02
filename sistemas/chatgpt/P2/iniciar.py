import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
os.chdir(BASE_DIR)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django
from django.core.management import execute_from_command_line


BIBLIOTECARIO_USERNAME = os.environ.get(
    "BIBLIOTECARIO_USERNAME", "bibliotecario"
)
BIBLIOTECARIO_PASSWORD = os.environ.get(
    "BIBLIOTECARIO_PASSWORD", "Biblioteca@2026"
)
BIBLIOTECARIO_EMAIL = os.environ.get(
    "BIBLIOTECARIO_EMAIL", "bibliotecario@example.com"
)


def preparar_sistema():
    # Cria as tabelas das aplicações instaladas e aplica migrações.
    execute_from_command_line(
        ["manage.py", "migrate", "--run-syncdb", "--noinput"]
    )

    django.setup()

    from django.contrib.auth import get_user_model
    from biblioteca.models import Perfil

    User = get_user_model()

    usuario, criado = User.objects.get_or_create(
        username=BIBLIOTECARIO_USERNAME,
        defaults={
            "email": BIBLIOTECARIO_EMAIL,
            "is_staff": True,
            "is_active": True,
        },
    )

    if criado:
        usuario.set_password(BIBLIOTECARIO_PASSWORD)
        usuario.save()
    else:
        usuario.email = BIBLIOTECARIO_EMAIL
        usuario.is_staff = True
        usuario.is_active = True
        usuario.save()

    Perfil.objects.update_or_create(
        usuario=usuario,
        defaults={"tipo": Perfil.BIBLIOTECARIO},
    )

    print("\n" + "=" * 48)
    print("BIBLIOTECA ONLINE")
    print("=" * 48)
    print(f"Usuário: {BIBLIOTECARIO_USERNAME}")
    print(f"E-mail: {BIBLIOTECARIO_EMAIL}")
    if criado:
        print(f"Senha inicial: {BIBLIOTECARIO_PASSWORD}")
    else:
        print("Senha existente preservada.")
    print("Endereço: http://127.0.0.1:8000")
    print("=" * 48 + "\n")


if __name__ == "__main__":
    preparar_sistema()
    execute_from_command_line(
        ["manage.py", "runserver", "127.0.0.1:8000"]
    )
