import os
import sys
import django
from django.core.management import execute_from_command_line

def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'biblioteca_project.settings')
    django.setup()

    print("Criando migrações para o aplicativo core (se houver alterações)...")
    execute_from_command_line(['manage.py', 'makemigrations', 'core'])

    print("Aplicando migrações do banco de dados...")
    execute_from_command_line(['manage.py', 'migrate'])

    print("Verificando/Criando usuário bibliotecário inicial...")
    from django.contrib.auth.models import User
    from core.models import Perfil

    username = 'admin_bib'
    email = 'admin@biblioteca.com'
    password = 'AdminPassword123'

    if not User.objects.filter(username=username).exists():
        user = User.objects.create_superuser(username=username, email=email, password=password)
        Perfil.objects.update_or_create(user=user, defaults={'tipo': 'bibliotecario'})
        print(f"\n[SUCESSO] Usuário bibliotecário criado com sucesso!")
        print(f"  - Username: {username}")
        print(f"  - Senha: {password}\n")
    else:
        print(f"\n[INFO] Usuário bibliotecário '{username}' já existe.\n")

    print("Iniciando o servidor em http://127.0.0.1:8000 ...")
    execute_from_command_line(['manage.py', 'runserver'])

if __name__ == '__main__':
    main()