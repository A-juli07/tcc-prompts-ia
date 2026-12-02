from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path("", views.inicio, name="inicio"),

    path(
        "cadastro/",
        views.cadastro,
        name="cadastro",
    ),
    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="biblioteca/login.html",
            redirect_authenticated_user=True,
        ),
        name="login",
    ),
    path("logout/", views.sair, name="logout"),

    path("livros/", views.livros, name="livros"),
    path("livros/novo/", views.livro_criar, name="livro_criar"),
    path(
        "livros/<int:pk>/editar/",
        views.livro_editar,
        name="livro_editar",
    ),
    path(
        "livros/<int:pk>/excluir/",
        views.livro_excluir,
        name="livro_excluir",
    ),

    path("emprestimos/", views.emprestimos, name="emprestimos"),
    path(
        "emprestimos/novo/",
        views.emprestimo_criar,
        name="emprestimo_criar",
    ),
    path(
        "emprestimos/<int:pk>/devolver/",
        views.emprestimo_devolver,
        name="emprestimo_devolver",
    ),

    path(
        "senha/",
        views.RedefinirSenhaView.as_view(),
        name="password_reset",
    ),
    path(
        "senha/redefinida/",
        views.RedefinirSenhaConcluidaView.as_view(),
        name="password_reset_done",
    ),
    path(
        "senha/confirmar/<uidb64>/<token>/",
        views.NovaSenhaView.as_view(),
        name="password_reset_confirm",
    ),
    path(
        "senha/concluida/",
        views.SenhaAlteradaView.as_view(),
        name="password_reset_complete",
    ),
]
