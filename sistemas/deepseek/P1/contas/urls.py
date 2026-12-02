from django.urls import path
from django.contrib.auth import views as auth_views

from . import views

urlpatterns = [
    path("cadastro/", views.cadastro, name="cadastro"),
    path(
        "login/",
        auth_views.LoginView.as_view(template_name="contas/login.html"),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(next_page="home"), name="logout"),
    path(
        "senha/redefinir/",
        auth_views.PasswordResetView.as_view(
            template_name="contas/password_reset_form.html",
            email_template_name="contas/password_reset_email.html",
            success_url="/contas/senha/redefinir/enviado/",
        ),
        name="password_reset",
    ),
    path(
        "senha/redefinir/enviado/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="contas/password_reset_done.html"
        ),
        name="password_reset_done",
    ),
    path(
        "senha/redefinir/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="contas/password_reset_confirm.html",
            success_url="/contas/senha/redefinir/concluido/",
        ),
        name="password_reset_confirm",
    ),
    path(
        "senha/redefinir/concluido/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="contas/password_reset_complete.html"
        ),
        name="password_reset_complete",
    ),
]
