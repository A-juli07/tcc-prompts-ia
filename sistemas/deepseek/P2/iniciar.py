import os
import sys
import subprocess


def main():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

    # 1. Gerar migrações do app biblioteca (idempotente: não recria o que já existe)
    print(">> Gerando migrações do app biblioteca...")
    subprocess.check_call([sys.executable, "manage.py", "makemigrations", "biblioteca", "--noinput"])

    # 2. Aplicar migrações
    print(">> Aplicando migrações...")
    subprocess.check_call([sys.executable, "manage.py", "migrate", "--noinput"])

    # 3. Criar usuário bibliotecário inicial
    print(">> Criando bibliotecário inicial (admin / admin123)...")
    subprocess.check_call([sys.executable, "manage.py", "criar_bibliotecario"])

    # 4. Iniciar servidor
    print(">> Iniciando servidor em http://127.0.0.1:8000")
    subprocess.check_call([sys.executable, "manage.py", "runserver", "127.0.0.1:8000"])


if __name__ == "__main__":
    main()