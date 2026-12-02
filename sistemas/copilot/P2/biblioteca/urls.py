from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("login/", views.user_login, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("cadastro/", views.register, name="register"),
    path("resetar-senha/", views.password_reset_request, name="password_reset_request"),
    path("resetar-senha/<uidb64>/<token>/", views.password_reset_confirm, name="password_reset_confirm"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("livros/", views.livro_list, name="livro_list"),
    path("livros/novo/", views.livro_novo, name="livro_novo"),
    path("livros/<int:pk>/editar/", views.livro_editar, name="livro_editar"),
    path("livros/<int:pk>/remover/", views.livro_remover, name="livro_remover"),
    path("emprestimos/", views.emprestimo_list, name="emprestimo_list"),
    path("emprestimos/novo/", views.emprestimo_novo, name="emprestimo_novo"),
    path("emprestimos/<int:pk>/devolver/", views.emprestimo_devolver, name="emprestimo_devolver"),
    path("meus-emprestimos/", views.meus_emprestimos, name="meus_emprestimos"),
]
