from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('registro/', views.registro, name='registro'),
    path('login/', auth_views.LoginView.as_view(template_name='biblioteca/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    # Redefinição de senha
    path('password_reset/', auth_views.PasswordResetView.as_view(template_name='biblioteca/password_reset.html'), name='password_reset'),
    path('password_reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='biblioteca/password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='biblioteca/password_reset_confirm.html'), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='biblioteca/password_reset_complete.html'), name='password_reset_complete'),

    # Livros
    path('livro/adicionar/', views.adicionar_livro, name='adicionar_livro'),
    path('livro/editar/<int:pk>/', views.editar_livro, name='editar_livro'),
    path('livro/remover/<int:pk>/', views.remover_livro, name='remover_livro'),

    # Empréstimos
    path('emprestimo/novo/', views.registrar_emprestimo, name='registrar_emprestimo'),
    path('emprestimo/devolver/<int:pk>/', views.registrar_devolucao, name='registrar_devolucao'),
]
