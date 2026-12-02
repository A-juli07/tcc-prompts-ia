
from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path("", views.inicio, name="inicio"),

    path("cadastro/", views.cadastro, name="cadastro"),
    path(
        "login/",
        views.LoginBibliotecaView.as_view(),
        name="login",
    ),
    path(
        "logout/",
        auth_views.LogoutView.as_view(),
        name="logout",
    ),

    path(
        "senha/redefinir/",
        views.RedefinirSenhaView.as_view(),
        name="password_reset",
    ),
    path(
        "senha/redefinida/",
        views.RedefinirSenhaConcluidaView.as_view(),
        name="password_reset_done",
    ),
    path(
        "senha/nova/<uidb64>/<token>/",
        views.ConfirmarNovaSenhaView.as_view(),
        name="password_reset_confirm",
    ),
    path(
        "senha/concluida/",
        views.SenhaRedefinidaView.as_view(),
        name="password_reset_complete",
    ),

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

    path(
        "meus-emprestimos/",
        views.meus_emprestimos,
        name="meus_emprestimos",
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
]
