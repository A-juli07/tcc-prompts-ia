from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("cadastro/", views.signup, name="signup"),

    path("livros/", views.livro_list, name="livro_list"),
    path("livros/novo/", views.livro_create, name="livro_create"),
    path("livros/<int:pk>/editar/", views.livro_update, name="livro_update"),
    path("livros/<int:pk>/excluir/", views.livro_delete, name="livro_delete"),

    path("emprestimos/", views.emprestimo_list, name="emprestimo_list"),
    path("emprestimos/novo/", views.emprestimo_create, name="emprestimo_create"),
    path("emprestimos/<int:pk>/devolver/", views.emprestimo_devolver, name="emprestimo_devolver"),
    path("meus-emprestimos/", views.meus_emprestimos, name="meus_emprestimos"),
]
