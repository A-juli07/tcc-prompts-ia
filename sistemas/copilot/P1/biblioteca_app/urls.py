from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("registro/", views.register_view, name="register"),
    path("livros/", views.book_list, name="book_list"),
    path("livros/novo/", views.book_create, name="book_create"),
    path("livros/<int:pk>/editar/", views.book_update, name="book_update"),
    path("livros/<int:pk>/excluir/", views.book_delete, name="book_delete"),
    path("emprestimos/", views.loan_list, name="loan_list"),
    path("emprestimos/novo/", views.loan_create, name="loan_create"),
    path("emprestimos/<int:pk>/devolver/", views.loan_return, name="loan_return"),
    path("meus-emprestimos/", views.my_loans, name="my_loans"),
]
