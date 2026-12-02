import os
import sys
from django.core.management import execute_from_command_line

def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'biblioteca_projeto.settings')

    print("Aplicando migrações do banco de dados...")
    execute_from_command_line(['manage.py', 'makemigrations', 'biblioteca'])
    execute_from_command_line(['manage.py', 'migrate'])

    print("Verificando/criando usuário bibliotecário inicial...")
    from django.contrib.auth.models import User
    from biblioteca.models import PerfilUsuario

    if not User.objects.filter(username='admin').exists():
        user = User.objects.create_superuser('admin', 'admin@biblioteca.com', 'admin123')
        PerfilUsuario.objects.get_or_create(user=user, tipo='bibliotecario')
        print("Usuário bibliotecário criado com sucesso!")
        print("Credenciais -> Usuário: admin | Senha: admin123")
    else:
        print("Usuário bibliotecário 'admin' já existe.")
        print("Credenciais -> Usuário: admin | Senha: admin123")

    print("Iniciando o servidor de desenvolvimento em http://127.0.0.1:8000 ...")
    execute_from_command_line(['manage.py', 'runserver', '127.0.0.1:8000'])

if __name__ == '__main__':
    main()
