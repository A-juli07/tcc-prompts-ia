import os
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

def ensure_environment():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    sys.path.insert(0, str(BASE_DIR))

def run_migrations():
    # Garante que exista uma migração inicial para a app biblioteca
    subprocess.run(
        [sys.executable, "manage.py", "makemigrations", "biblioteca"],
        cwd=str(BASE_DIR),
        check=False,
    )
    subprocess.run(
        [sys.executable, "manage.py", "migrate"],
        cwd=str(BASE_DIR),
        check=True,
    )

def create_initial_librarian():
    import django
    django.setup()

    from django.contrib.auth import get_user_model

    User = get_user_model()
    username = "bibliotecario"
    password = "admin123"

    if not User.objects.filter(username=username).exists():
        User.objects.create_user(
            username=username,
            email="bibliotecario@biblioteca.local",
            password=password,
            first_name="Bibliotecário",
            role="BIBLIOTECARIO",
            is_staff=True,
            is_superuser=False,
        )
        print("=" * 70)
        print("Usuário bibliotecário inicial criado com sucesso.")
        print(f"Usuário: {username}")
        print(f"Senha: {password}")
        print("Acesse http://127.0.0.1:8000")
        print("=" * 70)
    else:
        print("=" * 70)
        print("Usuário bibliotecário inicial já existe.")
        print(f"Usuário: {username}")
        print(f"Senha: {password}")
        print("Acesse http://127.0.0.1:8000")
        print("=" * 70)

def main():
    ensure_environment()
    run_migrations()
    create_initial_librarian()
    print("Iniciando servidor Django em http://127.0.0.1:8000...")
    subprocess.run(
        [sys.executable, "manage.py", "runserver", "127.0.0.1:8000"],
        cwd=str(BASE_DIR),
        check=True,
    )

if __name__ == "__main__":
    main()