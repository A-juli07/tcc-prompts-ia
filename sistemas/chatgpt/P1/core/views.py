
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import (
    LoginView,
    PasswordResetView,
    PasswordResetDoneView,
    PasswordResetConfirmView,
    PasswordResetCompleteView,
)
from django.db import transaction
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST

from .decorators import bibliotecario_required
from .forms import CadastroUsuarioForm, LivroForm, EmprestimoForm
from .models import Livro, Emprestimo


def inicio(request):
    contexto = {
        "total_livros": Livro.objects.count(),
        "livros_disponiveis": sum(
            livro.disponiveis for livro in Livro.objects.all()
        ),
    }
    return render(request, "core/inicio.html", contexto)


def cadastro(request):
    if request.user.is_authenticated:
        return redirect("inicio")

    if request.method == "POST":
        form = CadastroUsuarioForm(request.POST)

        if form.is_valid():
            usuario = form.save()
            login(request, usuario)
            messages.success(
                request,
                "Cadastro realizado com sucesso! Seu perfil é Leitor.",
            )
            return redirect("inicio")
    else:
        form = CadastroUsuarioForm()

    return render(request, "core/cadastro.html", {"form": form})


class LoginBibliotecaView(LoginView):
    template_name = "core/login.html"
    redirect_authenticated_user = True


class RedefinirSenhaView(PasswordResetView):
    template_name = "core/password_reset.html"
    email_template_name = "core/password_reset_email.txt"
    subject_template_name = "core/password_reset_subject.txt"
    success_url = "/senha/redefinida/"


class RedefinirSenhaConcluidaView(PasswordResetDoneView):
    template_name = "core/password_reset_done.html"


class ConfirmarNovaSenhaView(PasswordResetConfirmView):
    template_name = "core/password_reset_confirm.html"
    success_url = "/senha/concluida/"


class SenhaRedefinidaView(PasswordResetCompleteView):
    template_name = "core/password_reset_complete.html"


def livros(request):
    busca = request.GET.get("q", "").strip()

    lista = Livro.objects.all()

    if busca:
        lista = lista.filter(
            Q(titulo__icontains=busca)
            | Q(autor__icontains=busca)
            | Q(isbn__icontains=busca)
        )

    return render(
        request,
        "core/livros.html",
        {"livros": lista, "busca": busca},
    )


@bibliotecario_required
def livro_criar(request):
    if request.method == "POST":
        form = LivroForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Livro cadastrado com sucesso.")
            return redirect("livros")
    else:
        form = LivroForm()

    return render(
        request,
        "core/formulario.html",
        {"form": form, "titulo": "Cadastrar livro"},
    )


@bibliotecario_required
def livro_editar(request, pk):
    livro = get_object_or_404(Livro, pk=pk)

    if request.method == "POST":
        form = LivroForm(request.POST, instance=livro)

        if form.is_valid():
            form.save()
            messages.success(request, "Livro atualizado com sucesso.")
            return redirect("livros")
    else:
        form = LivroForm(instance=livro)

    return render(
        request,
        "core/formulario.html",
        {"form": form, "titulo": "Editar livro"},
    )


@bibliotecario_required
def livro_excluir(request, pk):
    livro = get_object_or_404(Livro, pk=pk)

    if request.method == "POST":
        try:
            livro.delete()
            messages.success(request, "Livro removido com sucesso.")
        except Exception:
            messages.error(
                request,
                "Este livro possui histórico de empréstimos "
                "e não pode ser removido. Preserve o histórico."
            )

        return redirect("livros")

    return render(
        request,
        "core/confirmacao.html",
        {
            "titulo": "Excluir livro",
            "mensagem": f'Deseja excluir o livro "{livro.titulo}"?',
            "cancelar_url": "livros",
        },
    )


@login_required
def meus_emprestimos(request):
    emprestimos = Emprestimo.objects.filter(
        usuario=request.user
    ).select_related("livro")

    return render(
        request,
        "core/meus_emprestimos.html",
        {"emprestimos": emprestimos},
    )


@bibliotecario_required
def emprestimos(request):
    registros = Emprestimo.objects.select_related(
        "livro", "usuario"
    )

    filtro = request.GET.get("filtro", "")

    if filtro == "atrasados":
        registros = registros.filter(
            data_devolucao__isnull=True,
            data_prevista_devolucao__lt=timezone.localdate(),
        )
    elif filtro == "abertos":
        registros = registros.filter(data_devolucao__isnull=True)
    elif filtro == "devolvidos":
        registros = registros.filter(
            data_devolucao__isnull=False
        )

    return render(
        request,
        "core/emprestimos.html",
        {
            "emprestimos": registros,
            "filtro": filtro,
        },
    )


@bibliotecario_required
def emprestimo_criar(request):
    if request.method == "POST":
        form = EmprestimoForm(request.POST)

        if form.is_valid():
            with transaction.atomic():
                livro = Livro.objects.select_for_update().get(
                    pk=form.cleaned_data["livro"].pk
                )

                if livro.disponiveis < 1:
                    form.add_error(
                        "livro",
                        "Não há exemplares disponíveis para empréstimo.",
                    )
                else:
                    emprestimo = form.save(commit=False)
                    emprestimo.livro = livro
                    emprestimo.data_emprestimo = timezone.localdate()
                    emprestimo.save()

                    messages.success(
                        request,
                        "Empréstimo registrado com sucesso.",
                    )
                    return redirect("emprestimos")
    else:
        form = EmprestimoForm()

    return render(
        request,
        "core/formulario.html",
        {"form": form, "titulo": "Registrar empréstimo"},
    )


@bibliotecario_required
@require_POST
def emprestimo_devolver(request, pk):
    with transaction.atomic():
        emprestimo = get_object_or_404(
            Emprestimo.objects.select_for_update(),
            pk=pk,
        )

        if emprestimo.data_devolucao is not None:
            messages.info(request, "Este empréstimo já foi devolvido.")
        else:
            emprestimo.data_devolucao = timezone.localdate()
            emprestimo.save(update_fields=["data_devolucao"])
            messages.success(request, "Devolução registrada com sucesso.")

    return redirect("emprestimos")
