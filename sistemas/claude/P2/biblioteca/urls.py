from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy

from . import views

urlpatterns = [
    path("", views.inicio, name="inicio"),

    # Autenticação
    path("cadastro/", views.cadastro, name="cadastro"),
    path(
        "entrar/",
        auth_views.LoginView.as_view(
            template_name="biblioteca/login.html", redirect_authenticated_user=True
        ),
        name="login",
    ),
    path("sair/", auth_views.LogoutView.as_view(), name="logout"),

    # Redefinição de senha (o e-mail é impresso no terminal)
    path(
        "senha/redefinir/",
        auth_views.PasswordResetView.as_view(
            template_name="biblioteca/senha/redefinir.html",
            email_template_name="biblioteca/senha/email_redefinicao.txt",
            subject_template_name="biblioteca/senha/assunto_email.txt",
            success_url=reverse_lazy("senha_redefinir_enviado"),
        ),
        name="senha_redefinir",
    ),
    path(
        "senha/redefinir/enviado/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="biblioteca/senha/redefinir_enviado.html"
        ),
        name="senha_redefinir_enviado",
    ),
    path(
        "senha/redefinir/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="biblioteca/senha/redefinir_confirmar.html",
            success_url=reverse_lazy("senha_redefinir_concluido"),
        ),
        name="senha_redefinir_confirmar",
    ),
    path(
        "senha/redefinir/concluido/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="biblioteca/senha/redefinir_concluido.html"
        ),
        name="senha_redefinir_concluido",
    ),

    # Livros
    path("livros/", views.livro_lista, name="livro_lista"),
    path("livros/novo/", views.livro_criar, name="livro_criar"),
    path("livros/<int:pk>/editar/", views.livro_editar, name="livro_editar"),
    path("livros/<int:pk>/remover/", views.livro_remover, name="livro_remover"),

    # Empréstimos
    path("emprestimos/", views.emprestimo_lista, name="emprestimo_lista"),
    path("emprestimos/novo/", views.emprestimo_criar, name="emprestimo_criar"),
    path(
        "emprestimos/<int:pk>/devolver/",
        views.emprestimo_devolver,
        name="emprestimo_devolver",
    ),
    path("meus-emprestimos/", views.meus_emprestimos, name="meus_emprestimos"),
]
