from django.urls import path
from . import views

urlpatterns = [
    path("", views.livros, name="livros"),

    path("novo/", views.livro_novo, name="livro_novo"),
    path("<int:pk>/editar/", views.livro_editar, name="livro_editar"),
    path(
        "<int:pk>/excluir/",
        views.livro_excluir,
        name="livro_excluir",
    ),

    path(
        "emprestimos/",
        views.emprestimos,
        name="emprestimos",
    ),
    path(
        "emprestimos/novo/",
        views.emprestimo_novo,
        name="emprestimo_novo",
    ),
    path(
        "emprestimos/<int:pk>/devolver/",
        views.emprestimo_devolver,
        name="emprestimo_devolver",
    ),
]
