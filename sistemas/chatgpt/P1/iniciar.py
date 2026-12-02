
import os
import sys

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "biblioteca.settings")

import django

django.setup()

from django.core.management import call_command
from django.contrib.auth import get_user_model


def iniciar():
    print("\n=== Biblioteca Online ===")

    print("\nVerificando e criando migrações...")
    call_command(
        "makemigrations",
        "core",
        interactive=False,
    )

    print("\nAplicando migrações do banco de dados...")
    call_command(
        "migrate",
        interactive=False,
    )

    Usuario = get_user_model()

    print("\nVerificando usuário bibliotecário inicial...")

    usuario, criado = Usuario.objects.get_or_create(
        username="bibliotecario",
        defaults={
            "email": "bibliotecario@biblioteca.local",
            "first_name": "Bibliotecário",
            "role": "BIBLIOTECARIO",
            "is_staff": True,
            "is_superuser": True,
            "is_active": True,
        },
    )

    if criado:
        usuario.set_password("Biblioteca@2026")
        usuario.save()
        print("Bibliotecário inicial criado.")
    else:
        alterado = False

        if usuario.role != "BIBLIOTECARIO":
            usuario.role = "BIBLIOTECARIO"
            alterado = True

        if not usuario.is_staff:
            usuario.is_staff = True
            alterado = True

        if not usuario.is_superuser:
            usuario.is_superuser = True
            alterado = True

        if alterado:
            usuario.save()

        print("Bibliotecário inicial já existe.")

    print("\nCredenciais do bibliotecário:")
    print("Usuário: bibliotecario")
    print("Senha: Biblioteca@2026")

    print("\nServidor: http://127.0.0.1:8000")
    print("Pressione CTRL+C para encerrar.\n")

    call_command(
        "runserver",
        "127.0.0.1:8000",
        use_reloader=False,
    )


if __name__ == "__main__":
    iniciar()
