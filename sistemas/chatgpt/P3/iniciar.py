import os
import sys
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
os.chdir(BASE_DIR)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

def executar(*args):
    subprocess.run(
        [sys.executable, "manage.py", *args],
        cwd=BASE_DIR,
        check=True,
    )

def criar_bibliotecario():
    import django
    django.setup()

    from django.contrib.auth import get_user_model
    from biblioteca.models import Perfil

    User = get_user_model()
    username = os.environ.get("BIBLIOTECARIO_USUARIO", "bibliotecario")
    password = os.environ.get(
        "BIBLIOTECARIO_SENHA", "Biblioteca@2026"
    )
    email = os.environ.get(
        "BIBLIOTECARIO_EMAIL", "bibliotecario@localhost"
    )

    usuario, criado = User.objects.get_or_create(
        username=username,
        defaults={
            "email": email,
            "is_staff": True,
            "is_superuser": True,
            "is_active": True,
        },
    )

    if criado:
        usuario.set_password(password)
        usuario.save()
    elif not usuario.is_active:
        usuario.is_active = True
        usuario.save(update_fields=["is_active"])

    perfil, _ = Perfil.objects.get_or_create(usuario=usuario)
    if perfil.tipo != Perfil.BIBLIOTECARIO:
        perfil.tipo = Perfil.BIBLIOTECARIO
        perfil.save(update_fields=["tipo"])

    print("\nBibliotecário inicial:")
    print(f"Usuário: {username}")
    print(
        "Senha: "
        + (password if criado else
           "(conta já existente; senha preservada)")
    )

def main():
    executar("migrate", "--noinput")
    criar_bibliotecario()
    executar("runserver", "127.0.0.1:8000")

if __name__ == "__main__":
    main()
