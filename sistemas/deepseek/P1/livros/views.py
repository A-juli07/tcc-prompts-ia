from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from contas.models import Perfil
from .forms import LivroForm, EmprestimoForm
from .models import Emprestimo, Livro


def _is_bibliotecario(user):
    if not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    perfil = getattr(user, "perfil", None)
    return bool(perfil and perfil.is_bibliotecario)


def home(request):
    livros_disponiveis = [l for l in Livro.objects.all() if l.disponivel][:8]
    return render(
        request,
        "home.html",
        {"livros_disponiveis": livros_disponiveis},
    )


@login_required
def lista_livros(request):
    livros = Livro.objects.all()
    return render(request, "livros/lista.html", {"livros": livros})


@login_required
@require_http_methods(["GET", "POST"])
def adicionar_livro(request):
    if not _is_bibliotecario(request.user):
        return HttpResponseForbidden("Acesso restrito a bibliotecários.")

    if request.method == "POST":
        form = LivroForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Livro adicionado com sucesso.")
            return redirect("livros:lista")
    else:
        form = LivroForm()

    return render(request, "livros/form.html", {"form": form, "titulo": "Adicionar livro"})


@login_required
@require_http_methods(["GET", "POST"])
def editar_livro(request, pk):
    if not _is_bibliotecario(request.user):
        return HttpResponseForbidden("Acesso restrito a bibliotecários.")

    livro = get_object_or_404(Livro, pk=pk)

    if request.method == "POST":
        form = LivroForm(request.POST, instance=livro)
        if form.is_valid():
            form.save()
            messages.success(request, "Livro atualizado com sucesso.")
            return redirect("livros:lista")
    else:
        form = LivroForm(instance=livro)

    return render(
        request,
        "livros/form.html",
        {"form": form, "titulo": f"Editar livro: {livro.titulo}"},
    )


@login_required
@require_http_methods(["GET", "POST"])
def excluir_livro(request, pk):
    if not _is_bibliotecario(request.user):
        return HttpResponseForbidden("Acesso restrito a bibliotecários.")

    livro = get_object_or_404(Livro, pk=pk)

    if request.method == "POST":
        livro.delete()
        messages.success(request, "Livro removido com sucesso.")
        return redirect("livros:lista")

    return render(request, "livros/confirmar_exclusao.html", {"livro": livro})


@login_required
def lista_emprestimos(request):
    if not _is_bibliotecario(request.user):
        return HttpResponseForbidden("Acesso restrito a bibliotecários.")

    emprestimos = Emprestimo.objects.select_related("livro", "usuario")
    hoje = timezone.localdate()
    return render(
        request,
        "livros/emprestimos.html",
        {"emprestimos": emprestimos, "hoje": hoje},
    )


@login_required
@require_http_methods(["GET", "POST"])
def novo_emprestimo(request):
    if not _is_bibliotecario(request.user):
        return HttpResponseForbidden("Acesso restrito a bibliotecários.")

    if request.method == "POST":
        form = EmprestimoForm(request.POST)
        if form.is_valid():
            emprestimo = form.save(commit=False)
            emprestimo.devolvido = False
            emprestimo.save()
            messages.success(request, "Empréstimo registrado com sucesso.")
            return redirect("livros:emprestimos")
    else:
        form = EmprestimoForm()

    return render(request, "livros/emprestimo_form.html", {"form": form})


@login_required
@require_http_methods(["POST"])
def registrar_devolucao(request, pk):
    if not _is_bibliotecario(request.user):
        return HttpResponseForbidden("Acesso restrito a bibliotecários.")

    emprestimo = get_object_or_404(Emprestimo, pk=pk)
    if not emprestimo.devolvido:
        emprestimo.devolvido = True
        emprestimo.data_devolucao = timezone.localdate()
        emprestimo.save()
        messages.success(request, "Devolução registrada com sucesso.")
    else:
        messages.info(request, "Este empréstimo já foi devolvido.")

    return redirect("livros:emprestimos")


@login_required
def meus_emprestimos(request):
    emprestimos = Emprestimo.objects.filter(usuario=request.user).select_related("livro")
    hoje = timezone.localdate()
    return render(
        request,
        "livros/meus_emprestimos.html",
        {"emprestimos": emprestimos, "hoje": hoje},
    )
