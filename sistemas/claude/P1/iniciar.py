#!/usr/bin/env python
"""Ponto de entrada único do sistema.

Executa, nesta ordem:
  1. geração/aplicação das migrações do banco de dados;
  2. criação do usuário bibliotecário inicial (se ainda não existir);
  3. inicialização do servidor em http://127.0.0.1:8000.
"""
import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

BIBLIOTECARIO_USUARIO = os.environ.get("BIBLIOTECARIO_USUARIO", "bibliotecario")
BIBLIOTECARIO_SENHA = os.environ.get("BIBLIOTECARIO_SENHA", "Biblioteca@2024")
BIBLIOTECARIO_EMAIL = os.environ.get(
    "BIBLIOTECARIO_EMAIL", "bibliotecario@biblioteca.local"
)


def criar_bibliotecario_inicial():
    from django.contrib.auth import get_user_model

    from biblioteca.models import Perfil

    User = get_user_model()
    usuario = User.objects.filter(username=BIBLIOTECARIO_USUARIO).first()
    criado = usuario is None

    if criado:
        usuario = User.objects.create_superuser(
            username=BIBLIOTECARIO_USUARIO,
            email=BIBLIOTECARIO_EMAIL,
            password=BIBLIOTECARIO_SENHA,
        )

    perfil, _ = Perfil.objects.get_or_create(usuario=usuario)
    if perfil.papel != Perfil.Papel.BIBLIOTECARIO:
        perfil.papel = Perfil.Papel.BIBLIOTECARIO
        perfil.save(update_fields=["papel"])

    print()
    print("=" * 60)
    if criado:
        print("Bibliotecário inicial criado:")
        print(f"  Usuário: {BIBLIOTECARIO_USUARIO}")
        print(f"  Senha:   {BIBLIOTECARIO_SENHA}")
    else:
        print(f"O usuário bibliotecário '{BIBLIOTECARIO_USUARIO}' já existe")
        print("(a senha não foi alterada).")
    print("=" * 60)
    print()


def main():
    import django
    from django.core.management import call_command

    django.setup()

    print(">>> Preparando o banco de dados...")
    call_command("makemigrations", "biblioteca", interactive=False)
    call_command("migrate", interactive=False)

    criar_bibliotecario_inicial()

    print(">>> Iniciando o servidor em http://127.0.0.1:8000 (Ctrl+C para sair)")
    print(">>> Links de redefinição de senha serão exibidos neste terminal.\n")
    try:
        call_command("runserver", "127.0.0.1:8000", "--noreload")
    except KeyboardInterrupt:
        print("\nServidor encerrado.")


if __name__ == "__main__":
    main()
