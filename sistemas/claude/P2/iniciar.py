"""
Ponto de entrada do sistema.

Uso:  python iniciar.py

Este script:
  1. gera e aplica as migrações do banco de dados (SQLite);
  2. cria o usuário bibliotecário inicial (se ainda não existir);
  3. inicia o servidor em http://127.0.0.1:8000.
"""
import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings"

USUARIO_INICIAL = "bibliotecario"
SENHA_INICIAL = "Biblioteca@123"
EMAIL_INICIAL = "bibliotecario@biblioteca.local"
ENDERECO = "127.0.0.1:8000"


def configurar_saida():
    """Evita erros de codificação em terminais que não suportam UTF-8."""
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(errors="replace")


def criar_bibliotecario_inicial():
    from django.contrib.auth import get_user_model

    from biblioteca.models import Perfil

    Usuario = get_user_model()
    usuario, criado = Usuario.objects.get_or_create(
        username=USUARIO_INICIAL,
        defaults={"email": EMAIL_INICIAL, "first_name": "Bibliotecário"},
    )
    if criado:
        usuario.set_password(SENHA_INICIAL)
        usuario.save()

    Perfil.objects.update_or_create(
        usuario=usuario, defaults={"tipo": Perfil.BIBLIOTECARIO}
    )

    print("")
    print("=" * 60)
    if criado:
        print(" Bibliotecário inicial criado.")
        print(f"   Usuário: {USUARIO_INICIAL}")
        print(f"   Senha:   {SENHA_INICIAL}")
    else:
        print(f" O usuário '{USUARIO_INICIAL}' já existe (senha não alterada).")
        print(f"   Senha inicial de referência: {SENHA_INICIAL}")
    print("=" * 60)
    print("")


def main():
    configurar_saida()

    try:
        import django
        from django.core.management import call_command
    except ImportError:
        print("Django não encontrado. Execute: pip install -r requirements.txt")
        sys.exit(1)

    django.setup()

    print("Preparando o banco de dados...")
    call_command("makemigrations", "biblioteca", interactive=False)
    call_command("migrate", interactive=False)

    criar_bibliotecario_inicial()

    print(f"Iniciando o servidor em http://{ENDERECO}  (Ctrl+C para encerrar)")
    print("Links de redefinição de senha serão exibidos neste terminal.")
    # use_reloader=False evita que o script seja executado duas vezes.
    call_command("runserver", ENDERECO, use_reloader=False)


if __name__ == "__main__":
    main()
