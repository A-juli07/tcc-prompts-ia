from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('registro/', views.registro, name='registro'),
    path('login/', auth_views.LoginView.as_view(template_name='biblioteca/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    # Redefinição de senha
    path('password_reset/', auth_views.PasswordResetView.as_view(template_name='biblioteca/password_reset_form.html', email_template_name='biblioteca/password_reset_email.html', success_url='/password_reset/done/'), name='password_reset'),
    path('password_reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='biblioteca/password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='biblioteca/password_reset_confirm.html', success_url='/reset/done/'), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='biblioteca/password_reset_complete.html'), name='password_reset_complete'),

    # Livros
    path('livros/', views.lista_livros, name='lista_livros'),
    path('livros/adicionar/', views.adicionar_livro, name='adicionar_livro'),
    path('livros/<int:pk>/editar/', views.editar_livro, name='editar_livro'),
    path('livros/<int:pk>/remover/', views.remover_livro, name='remover_livro'),

    # Empréstimos
    path('emprestimos/', views.meus_emprestimos, name='meus_emprestimos'),
    path('emprestimos/gerenciar/', views.gerenciar_emprestimos, name='gerenciar_emprestimos'),
    path('emprestimos/novo/', views.registrar_emprestimo, name='registrar_emprestimo'),
    path('emprestimos/<int:pk>/devolver/', views.registrar_devolucao, name='registrar_devolucao'),
]
