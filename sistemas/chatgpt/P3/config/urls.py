from django.contrib import admin
from django.urls import include, path
from django.contrib.auth import views as auth_views
from biblioteca import views

urlpatterns = [
    path("admin/", admin.site.urls),

    path("", views.inicio, name="inicio"),
    path("cadastro/", views.cadastro, name="cadastro"),

    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="registration/login.html"
        ),
        name="login",
    ),
    path("logout/", views.sair, name="logout"),

    path(
        "senha/redefinir/",
        auth_views.PasswordResetView.as_view(
            template_name="registration/password_reset_form.html",
            email_template_name=(
                "registration/password_reset_email.html"
            ),
            subject_template_name=(
                "registration/password_reset_subject.txt"
            ),
            success_url="/senha/redefinir/enviado/",
        ),
        name="password_reset",
    ),
    path(
        "senha/redefinir/enviado/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="registration/password_reset_done.html"
        ),
        name="password_reset_done",
    ),
    path(
        "senha/redefinir/confirmar/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name=(
                "registration/password_reset_confirm.html"
            ),
            success_url="/senha/redefinir/concluido/",
        ),
        name="password_reset_confirm",
    ),
    path(
        "senha/redefinir/concluido/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name=(
                "registration/password_reset_complete.html"
            )
        ),
        name="password_reset_complete",
    ),

    path("livros/", include("biblioteca.urls")),
]
