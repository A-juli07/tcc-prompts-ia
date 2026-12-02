from functools import wraps

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import CadastroForm, EmprestimoForm, LivroForm
from .models import Emprestimo, Livro, Perfil


def is_bibliotecario(user):
    return hasattr(user, "perfil") and user.perfil.tipo == "bibliotecario"


def bibliotecario_required(view_func):
    @wraps(view_func)
    @login_required
    def _wrapped(request, *args, **kwargs):
        if not is_bibliotecario(request.user):
            raise PermissionDenied("Apenas bibliotecários podem acessar esta área.")
        return view_func(request, *args, **kwargs)
    return _wrapped


def home(request):
    return render(request, "core/home.html")


def signup(request):
    if request.user.is_authenticated:
        return redirect("home")
    if request.method == "POST":
        form = CadastroForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Cadastro realizado com sucesso! Bem-vindo(a).")
            return redirect("home")
    else:
        form = CadastroForm()
    return render(request, "core/signup.html", {"form": form})


# ---------- Livros ----------

@login_required
def livro_list(request):
    livros = Livro.objects.all()
    return render(request, "core/livro_list.html", {"livros": livros})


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
    return render(request, "core/livro_form.html", {"form": form, "titulo": "Adicionar Livro"})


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
    return render(request, "core/livro_form.html", {"form": form, "titulo": "Editar Livro"})


@bibliotecario_required
def livro_delete(request, pk):
    livro = get_object_or_404(Livro, pk=pk)
    if request.method == "POST":
        livro.delete()
        messages.success(request, "Livro removido com sucesso.")
        return redirect("livro_list")
    return render(request, "core/livro_confirm_delete.html", {"livro": livro})


# ---------- Empréstimos ----------

@bibliotecario_required
def emprestimo_list(request):
    emprestimos = Emprestimo.objects.select_related("livro", "usuario").all()
    apenas_atrasados = request.GET.get("atrasados") == "1"
    if apenas_atrasados:
        hoje = timezone.localdate()
        emprestimos = emprestimos.filter(data_devolucao__isnull=True, data_prevista_devolucao__lt=hoje)
    return render(request, "core/emprestimo_list.html", {
        "emprestimos": emprestimos,
        "apenas_atrasados": apenas_atrasados,
    })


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
    return render(request, "core/emprestimo_form.html", {"form": form, "titulo": "Novo Empréstimo"})


@bibliotecario_required
def emprestimo_devolver(request, pk):
    emprestimo = get_object_or_404(Emprestimo, pk=pk)
    if emprestimo.data_devolucao is None:
        emprestimo.data_devolucao = timezone.localdate()
        emprestimo.save()
        messages.success(request, "Devolução registrada com sucesso.")
    else:
        messages.info(request, "Este empréstimo já foi devolvido.")
    return redirect("emprestimo_list")


@login_required
def meus_emprestimos(request):
    emprestimos = Emprestimo.objects.filter(usuario=request.user).select_related("livro")
    return render(request, "core/meus_emprestimos.html", {"emprestimos": emprestimos})
