#!/usr/bin/env python
"""
Script de inicialização do sistema de biblioteca.
Aplica migrações, cria o bibliotecário inicial e inicia o servidor.
"""
import os
import sys
import subprocess


def main():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "biblioteca.settings")

    # Aplica migrações
    print(">>> Aplicando migrações...")
    subprocess.run([sys.executable, "manage.py", "makemigrations", "core"], check=True)
    subprocess.run([sys.executable, "manage.py", "migrate"], check=True)

    # Cria o usuário bibliotecário inicial
    import django
    django.setup()

    from django.contrib.auth.models import User
    from core.models import Perfil

    usuario = "bibliotecario"
    senha = "biblioteca123"
    email = "bibliotecario@biblioteca.com"

    if not User.objects.filter(username=usuario).exists():
        user = User.objects.create_user(
            username=usuario, email=email, password=senha,
            first_name="Bibliotecário", last_name="Inicial",
        )
        user.is_staff = True
        user.save()
        Perfil.objects.create(usuario=user, tipo="bibliotecario")
        print(f">>> Bibliotecário criado: usuário='{usuario}' senha='{senha}'")
    else:
        print(f">>> Bibliotecário já existe: usuário='{usuario}'")

    # Inicia o servidor
    print(">>> Iniciando servidor em http://127.0.0.1:8000")
    subprocess.run([sys.executable, "manage.py", "runserver", "127.0.0.1:8000"])


if __name__ == "__main__":
    main()
