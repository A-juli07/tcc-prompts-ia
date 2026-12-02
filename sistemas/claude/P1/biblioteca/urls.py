from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    # Autenticação
    path("cadastro/", views.cadastro, name="cadastro"),
    path(
        "login/",
        auth_views.LoginView.as_view(redirect_authenticated_user=True),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    # Redefinição de senha (o e-mail é impresso no terminal)
    path(
        "senha/redefinir/",
        auth_views.PasswordResetView.as_view(),
        name="password_reset",
    ),
    path(
        "senha/redefinir/enviado/",
        auth_views.PasswordResetDoneView.as_view(),
        name="password_reset_done",
    ),
    path(
        "senha/redefinir/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(),
        name="password_reset_confirm",
    ),
    path(
        "senha/redefinir/concluido/",
        auth_views.PasswordResetCompleteView.as_view(),
        name="password_reset_complete",
    ),
    # Livros
    path("livros/", views.livros_lista, name="livros_lista"),
    path("livros/novo/", views.livro_criar, name="livro_criar"),
    path("livros/<int:pk>/editar/", views.livro_editar, name="livro_editar"),
    path("livros/<int:pk>/excluir/", views.livro_excluir, name="livro_excluir"),
    # Empréstimos
    path("emprestimos/", views.emprestimos_lista, name="emprestimos"),
    path("emprestimos/novo/", views.emprestimo_criar, name="emprestimo_criar"),
    path(
        "emprestimos/<int:pk>/devolver/",
        views.emprestimo_devolver,
        name="emprestimo_devolver",
    ),
]
