from django.urls import path
from . import views

app_name = "livros"

urlpatterns = [
    path("", views.lista_livros, name="lista"),
    path("adicionar/", views.adicionar_livro, name="adicionar"),
    path("<int:pk>/editar/", views.editar_livro, name="editar"),
    path("<int:pk>/excluir/", views.excluir_livro, name="excluir"),
    path("emprestimos/", views.lista_emprestimos, name="emprestimos"),
    path("emprestimos/novo/", views.novo_emprestimo, name="novo_emprestimo"),
    path(
        "emprestimos/<int:pk>/devolucao/",
        views.registrar_devolucao,
        name="devolucao",
    ),
    path("meus-emprestimos/", views.meus_emprestimos, name="meus_emprestimos"),
]
