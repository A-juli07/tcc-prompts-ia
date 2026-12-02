from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),

    # Autenticação
    path("cadastro/", views.cadastro, name="cadastro"),
    path("login/", views.BibliotecaLoginView.as_view(), name="login"),
    path("logout/", views.BibliotecaLogoutView.as_view(), name="logout"),
    path("senha/redefinir/", views.BibliotecaPasswordResetView.as_view(), name="password_reset"),
    path("senha/redefinir/enviado/", views.BibliotecaPasswordResetDoneView.as_view(), name="password_reset_done"),
    path(
        "senha/redefinir/<uidb64>/<token>/",
        views.BibliotecaPasswordResetConfirmView.as_view(),
        name="password_reset_confirm",
    ),
    path(
        "senha/redefinir/concluido/",
        views.BibliotecaPasswordResetCompleteView.as_view(),
        name="password_reset_complete",
    ),

    # Livros (bibliotecário)
    path("livros/", views.livro_list, name="livro_list"),
    path("livros/novo/", views.livro_create, name="livro_create"),
    path("livros/<int:pk>/editar/", views.livro_update, name="livro_update"),
    path("livros/<int:pk>/remover/", views.livro_delete, name="livro_delete"),

    # Empréstimos (bibliotecário)
    path("emprestimos/", views.emprestimo_list, name="emprestimo_list"),
    path("emprestimos/novo/", views.emprestimo_create, name="emprestimo_create"),
    path("emprestimos/<int:pk>/devolver/", views.emprestimo_devolver, name="emprestimo_devolver"),
    path("emprestimos/<int:pk>/remover/", views.emprestimo_delete, name="emprestimo_delete"),

    # Empréstimos (leitor)
    path("meus-emprestimos/", views.meus_emprestimos, name="meus_emprestimos"),
]
