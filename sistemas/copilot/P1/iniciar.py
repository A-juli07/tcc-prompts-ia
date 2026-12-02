import os
import subprocess
import sys

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "biblioteca_project.settings")

import django

django.setup()

from django.contrib.auth import get_user_model
from django.core.management import call_command

# Cria as migrações do app, se ainda não existirem
call_command("makemigrations", "biblioteca_app", interactive=False)

# Aplica todas as migrações
call_command("migrate", interactive=False)

# Cria o usuário bibliotecário inicial
User = get_user_model()
username = "bibliotecario"
password = "Admin123!"

user = User.objects.filter(username=username).first()
if not user:
    user = User.objects.create_user(
        username=username,
        password=password,
        email="bibliotecario@biblioteca.local",
    )
    user.is_staff = True
    user.save()
    profile = user.profile
    profile.role = "bibliotecario"
    profile.save()
else:
    user.is_staff = True
    user.save()
    profile = user.profile
    profile.role = "bibliotecario"
    profile.save()

print("\n" + "=" * 60)
print("Sistema de Biblioteca Online iniciado.")
print("Credenciais do bibliotecário inicial:")
print(f"Usuário: {username}")
print(f"Senha: {password}")
print("URL: http://127.0.0.1:8000")
print("=" * 60 + "\n")

subprocess.run(
    [sys.executable, "manage.py", "runserver", "127.0.0.1:8000"],
    check=True,
)