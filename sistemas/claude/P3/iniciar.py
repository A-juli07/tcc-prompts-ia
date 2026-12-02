"""
Ponto de entrada único do sistema.

Uso:  python iniciar.py

Aplica as migrações, cria o bibliotecário inicial (se ainda não existir)
e inicia o servidor em http://127.0.0.1:8000.
"""
import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
os.chdir(BASE_DIR)
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django  # noqa: E402
from django.core.management import call_command  # noqa: E402

BIBLIOTECARIO_USERNAME = "bibliotecario"
BIBLIOTECARIO_EMAIL = "bibliotecario@biblioteca.local"
BIBLIOTECARIO_SENHA = "Biblio#2026"

ENDERECO = "127.0.0.1:8000"


def criar_bibliotecario_inicial():
    from accounts.models import Usuario

    if Usuario.objects.filter(username=BIBLIOTECARIO_USERNAME).exists():
        print("\n[ok] Bibliotecário inicial já existe (nenhuma alteração feita).")
        return

    Usuario.objects.create_user(
        username=BIBLIOTECARIO_USERNAME,
        email=BIBLIOTECARIO_EMAIL,
        password=BIBLIOTECARIO_SENHA,
        first_name="Bibliotecário",
        last_name="Inicial",
        perfil=Usuario.Perfil.BIBLIOTECARIO,
        is_staff=True,
        is_superuser=True,
    )
    print("\n" + "=" * 60)
    print(" Bibliotecário inicial criado")
    print(f"   Usuário: {BIBLIOTECARIO_USERNAME}")
    print(f"   Senha:   {BIBLIOTECARIO_SENHA}")
    print("=" * 60)


def main():
    django.setup()

    print("[1/3] Gerando e aplicando migrações do banco de dados...")
    call_command("makemigrations", "accounts", "livros", interactive=False)
    call_command("migrate", interactive=False)

    print("[2/3] Verificando bibliotecário inicial...")
    criar_bibliotecario_inicial()

    print(f"\n[3/3] Iniciando servidor em http://{ENDERECO}  (Ctrl+C para encerrar)\n")
    call_command("runserver", ENDERECO, use_reloader=False)


if __name__ == "__main__":
    main()
