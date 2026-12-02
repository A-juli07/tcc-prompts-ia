from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),

    path("login/", views.CustomLoginView.as_view(), name="login"),
    path("logout/", views.logout_view, name="logout"),

    path("cadastro/", views.signup_view, name="signup"),

    path("reset-senha/", views.password_reset_request, name="password_reset_request"),
    path("reset-senha/enviado/", views.password_reset_done, name="password_reset_done"),
    path("reset-senha/<uidb64>/<token>/", views.password_reset_confirm, name="password_reset_confirm"),
    path("reset-senha/concluido/", views.password_reset_complete, name="password_reset_complete"),

    path("livros/", views.book_list, name="book_list"),
    path("livros/novo/", views.book_create, name="book_create"),
    path("livros/<int:pk>/editar/", views.book_update, name="book_update"),
    path("livros/<int:pk>/remover/", views.book_delete, name="book_delete"),

    path("emprestimos/", views.loan_list, name="loan_list"),
    path("emprestimos/novo/", views.loan_create, name="loan_create"),
    path("emprestimos/<int:pk>/devolver/", views.loan_return, name="loan_return"),
    path("meus-emprestimos/", views.my_loans, name="my_loans"),
]
