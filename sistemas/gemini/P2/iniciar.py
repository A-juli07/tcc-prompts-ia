import os
import sys
import django

def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    try:
        django.setup()
    except Exception as exc:
        raise ImportError(
            "Não foi possível importar o Django. Certifique-se de que "
            "as dependências estão instaladas no ambiente."
        ) from exc

    from django.core.management import call_command
    from django.contrib.auth.models import User
    from biblioteca.models import Perfil

    print("Aplicando migrações do banco de dados...")
    call_command('makemigrations', 'biblioteca')
    call_command('migrate')

    username = 'admin'
    email = 'admin@biblioteca.com'
    senha = 'adminpassword123'

    if not User.objects.filter(username=username).exists():
        print(f"Criando usuário bibliotecário inicial ({username})...")
        user = User.objects.create_superuser(username=username, email=email, password=senha)
        perfil, _ = Perfil.objects.get_or_create(user=user)
        perfil.is_bibliotecario = True
        perfil.save()
        print("\n" + "="*50)
        print(" CREDENCIAIS DO BIBLIOTECÁRIO INICIAL:")
        print(f" Usuário: {username}")
        print(f" Senha: {senha}")
        print("="*50 + "\n")
    else:
        print(f"Usuário bibliotecário '{username}' já existe.")

    print("Iniciando o servidor em http://127.0.0.1:8000 ...")
    call_command('runserver', '127.0.0.1:8000')

if __name__ == '__main__':
    main()