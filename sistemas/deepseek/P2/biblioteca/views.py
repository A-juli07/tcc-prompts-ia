from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.views import (
    LoginView,
    LogoutView,
    PasswordResetView,
    PasswordResetDoneView,
    PasswordResetConfirmView,
    PasswordResetCompleteView,
)
from django.shortcuts import redirect, render, get_object_or_404
from django.urls import reverse_lazy
from django.utils import timezone

from .forms import CadastroUsuarioForm, LivroForm, EmprestimoForm
from .models import Livro, Emprestimo, Perfil


# ---------- Helpers ----------
def is_bibliotecario(user):
    if not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    perfil = getattr(user, "perfil", None)
    return perfil is not None and perfil.tipo == Perfil.BIBLIOTECARIO


bibliotecario_required = user_passes_test(
    is_bibliotecario,
    login_url="login",
    redirect_field_name=None,
)


# ---------- Home ----------
def home(request):
    livros = Livro.objects.all()
    return render(request, "biblioteca/home.html", {"livros": livros})


# ---------- Autenticação ----------
def cadastro(request):
    if request.user.is_authenticated:
        return redirect("home")
    if request.method == "POST":
        form = CadastroUsuarioForm(request.POST)
        if form.is_valid():
            user = form.save()
            # O sinal cria o perfil como LEITOR automaticamente.
            login(request, user)
            messages.success(request, "Cadastro realizado com sucesso! Bem-vindo(a).")
            return redirect("home")
    else:
        form = CadastroUsuarioForm()
    return render(request, "biblioteca/cadastro.html", {"form": form})


class BibliotecaLoginView(LoginView):
    template_name = "biblioteca/login.html"


class BibliotecaLogoutView(LogoutView):
    template_name = "biblioteca/logout.html"


class BibliotecaPasswordResetView(PasswordResetView):
    template_name = "biblioteca/redefinir_senha.html"
    email_template_name = "biblioteca/redefinir_senha_email.txt"
    success_url = reverse_lazy("password_reset_done")

    def form_valid(self, form):
        messages.info(
            self.request,
            "Se o e-mail existir, o link de redefinição foi exibido no terminal.",
        )
        return super().form_valid(form)


class BibliotecaPasswordResetDoneView(PasswordResetDoneView):
    template_name = "biblioteca/redefinir_senha_enviado.html"


class BibliotecaPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = "biblioteca/redefinir_senha_confirmar.html"
    success_url = reverse_lazy("password_reset_complete")


class BibliotecaPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = "biblioteca/redefinir_senha_concluido.html"


# ---------- Livros ----------
@bibliotecario_required
def livro_list(request):
    livros = Livro.objects.all()
    return render(request, "biblioteca/livro_list.html", {"livros": livros})


@bibliotecario_required
def livro_create(request):
    if request.method == "POST":
        form = LivroForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Livro cadastrado com sucesso.")
            return redirect("livro_list")
    else:
        form = LivroForm()
    return render(request, "biblioteca/livro_form.html", {"form": form, "titulo": "Adicionar livro"})


@bibliotecario_required
def livro_update(request, pk):
    livro = get_object_or_404(Livro, pk=pk)
    if request.method == "POST":
        form = LivroForm(request.POST, instance=livro)
        if form.is_valid():
            form.save()
            messages.success(request, "Livro atualizado com sucesso.")
            return redirect("livro_list")
    else:
        form = LivroForm(instance=livro)
    return render(
        request,
        "biblioteca/livro_form.html",
        {"form": form, "titulo": f"Editar livro: {livro.titulo}"},
    )


@bibliotecario_required
def livro_delete(request, pk):
    livro = get_object_or_404(Livro, pk=pk)
    if request.method == "POST":
        livro.delete()
        messages.success(request, "Livro removido com sucesso.")
        return redirect("livro_list")
    return render(request, "biblioteca/livro_confirm_delete.html", {"livro": livro})


# ---------- Empréstimos ----------
@bibliotecario_required
def emprestimo_list(request):
    emprestimos = Emprestimo.objects.select_related("livro", "usuario").all()
    return render(request, "biblioteca/emprestimo_list.html", {"emprestimos": emprestimos})


@bibliotecario_required
def emprestimo_create(request):
    if request.method == "POST":
        form = EmprestimoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Empréstimo registrado com sucesso.")
            return redirect("emprestimo_list")
    else:
        form = EmprestimoForm()
    return render(
        request,
        "biblioteca/emprestimo_form.html",
        {"form": form, "titulo": "Registrar empréstimo"},
    )


@bibliotecario_required
def emprestimo_devolver(request, pk):
    emprestimo = get_object_or_404(Emprestimo, pk=pk)
    if request.method == "POST":
        if emprestimo.data_devolucao is None:
            emprestimo.data_devolucao = timezone.localdate()
            emprestimo.save()
            messages.success(request, "Devolução registrada.")
        return redirect("emprestimo_list")
    return render(request, "biblioteca/emprestimo_confirm_delete.html", {"emprestimo": emprestimo})


@bibliotecario_required
def emprestimo_delete(request, pk):
    emprestimo = get_object_or_404(Emprestimo, pk=pk)
    if request.method == "POST":
        emprestimo.delete()
        messages.success(request, "Empréstimo removido do histórico.")
        return redirect("emprestimo_list")
    return render(request, "biblioteca/emprestimo_confirm_delete.html", {"emprestimo": emprestimo})


@login_required
def meus_emprestimos(request):
    emprestimos = (
        Emprestimo.objects.select_related("livro")
        .filter(usuario=request.user)
        .order_by("-data_emprestimo")
    )
    return render(request, "biblioteca/meus_emprestimos.html", {"emprestimos": emprestimos})
