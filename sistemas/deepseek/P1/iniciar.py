"""
Script de inicialização do sistema de biblioteca.

- Gera as migrações das apps do projeto (contas, livros).
- Aplica as migrações do banco de dados.
- Cria o usuário bibliotecário inicial (se não existir).
- Inicia o servidor de desenvolvimento em http://127.0.0.1:8000
"""

import os
import sys

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "biblioteca.settings")

import django  # noqa: E402

django.setup()

from django.core.management import call_command  # noqa: E402
from django.contrib.auth import get_user_model  # noqa: E402
from contas.models import Perfil  # noqa: E402


def criar_bibliotecario():
    User = get_user_model()
    username = "bibliotecario"
    email = "bibliotecario@biblioteca.local"
    password = "biblio123"

    user = User.objects.filter(username=username).first()
    if user is None:
        user = User.objects.create_user(
            username=username, email=email, password=password
        )
        user.is_staff = True
        user.save()
        print(f"[+] Bibliotecário criado: usuário='{username}' senha='{password}'")
    else:
        print(f"[=] Bibliotecário já existe: usuário='{username}'")

    perfil, criado = Perfil.objects.get_or_create(usuario=user)
    if criado or perfil.tipo != Perfil.BIBLIOTECARIO:
        perfil.tipo = Perfil.BIBLIOTECARIO
        perfil.save()
        print("[+] Perfil do bibliotecário ajustado.")


def main():
    print("[*] Gerando migrações das apps do projeto...")
    call_command("makemigrations", "contas", "livros", interactive=False, verbosity=1)

    print("[*] Aplicando migrações...")
    call_command("migrate", interactive=False, verbosity=1)

    print("[*] Verificando/criando usuário bibliotecário inicial...")
    criar_bibliotecario()

    print("[*] Iniciando servidor em http://127.0.0.1:8000 ...")
    os.execl(
        sys.executable,
        sys.executable,
        "manage.py",
        "runserver",
        "127.0.0.1:8000",
    )


if __name__ == "__main__":
    main()