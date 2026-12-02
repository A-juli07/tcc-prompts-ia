from functools import wraps

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import (
    PasswordResetView,
    PasswordResetDoneView,
    PasswordResetConfirmView,
    PasswordResetCompleteView,
)
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Q
from django.http import HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import CadastroForm, EmprestimoForm, LivroForm
from .models import Emprestimo, Livro, Perfil

def perfil_do(usuario):
    if not usuario.is_authenticated:
        return None
    perfil, _ = Perfil.objects.get_or_create(
        usuario=usuario,
        defaults={"tipo": Perfil.LEITOR},
    )
    return perfil

def bibliotecario_required(view_func):
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        perfil = perfil_do(request.user)
        if perfil.tipo != Perfil.BIBLIOTECARIO:
            raise PermissionDenied(
                "Esta funcionalidade é exclusiva de bibliotecários."
            )
        return view_func(request, *args, **kwargs)
    return wrapper

def inicio(request):
    contexto = {
        "total_livros": Livro.objects.count(),
        "livros_disponiveis": sum(
            livro.quantidade_disponivel
            for livro in Livro.objects.all()
        ),
    }

    if request.user.is_authenticated:
        contexto["perfil"] = perfil_do(request.user)
        contexto["meus_emprestimos_ativos"] = Emprestimo.objects.filter(
            usuario=request.user,
            data_devolucao_real__isnull=True,
        ).count()

        if contexto["perfil"].tipo == Perfil.BIBLIOTECARIO:
            contexto["total_emprestimos_ativos"] = Emprestimo.objects.filter(
                data_devolucao_real__isnull=True
            ).count()
            contexto["total_atrasados"] = Emprestimo.objects.filter(
                data_devolucao_real__isnull=True,
                data_prevista_devolucao__lt=timezone.localdate(),
            ).count()

    return render(request, "biblioteca/inicio.html", contexto)

def cadastro(request):
    if request.user.is_authenticated:
        return redirect("inicio")

    if request.method == "POST":
        form = CadastroForm(request.POST)
        if form.is_valid():
            usuario = form.save()
            login(request, usuario)
            messages.success(
                request,
                "Cadastro realizado. Bem-vindo à biblioteca!",
            )
            return redirect("inicio")
    else:
        form = CadastroForm()

    return render(request, "biblioteca/cadastro.html", {"form": form})

@login_required
def sair(request):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])
    logout(request)
    messages.success(request, "Você saiu da sua conta.")
    return redirect("inicio")

def livros(request):
    consulta = request.GET.get("q", "").strip()
    lista = Livro.objects.all()

    if consulta:
        lista = lista.filter(
            Q(titulo__icontains=consulta)
            | Q(autor__icontains=consulta)
            | Q(isbn__icontains=consulta)
        )

    return render(
        request,
        "biblioteca/livros.html",
        {
            "livros": lista,
            "consulta": consulta,
            "perfil": perfil_do(request.user),
        },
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
        "biblioteca/livro_form.html",
        {"form": form, "titulo_pagina": "Adicionar livro"},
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
        "biblioteca/livro_form.html",
        {"form": form, "titulo_pagina": "Editar livro", "livro": livro},
    )

@bibliotecario_required
def livro_excluir(request, pk):
    livro = get_object_or_404(Livro, pk=pk)

    if request.method == "POST":
        if livro.emprestimos.exists():
            messages.error(
                request,
                "Este livro possui histórico de empréstimos e não pode "
                "ser excluído. Você pode manter o registro no catálogo.",
            )
            return redirect("livros")

        livro.delete()
        messages.success(request, "Livro removido com sucesso.")
        return redirect("livros")

    return render(
        request,
        "biblioteca/livro_confirmar_exclusao.html",
        {"livro": livro},
    )

@login_required
def emprestimos(request):
    perfil = perfil_do(request.user)
    consulta = request.GET.get("status", "todos")

    if perfil.tipo == Perfil.BIBLIOTECARIO:
        lista = Emprestimo.objects.select_related(
            "livro", "usuario"
        ).all()
    else:
        lista = Emprestimo.objects.select_related("livro").filter(
            usuario=request.user
        )

    if consulta == "ativos":
        lista = lista.filter(data_devolucao_real__isnull=True)
    elif consulta == "devolvidos":
        lista = lista.filter(data_devolucao_real__isnull=False)
    elif consulta == "atrasados":
        lista = lista.filter(
            data_devolucao_real__isnull=True,
            data_prevista_devolucao__lt=timezone.localdate(),
        )

    return render(
        request,
        "biblioteca/emprestimos.html",
        {
            "emprestimos": lista,
            "perfil": perfil,
            "status_selecionado": consulta,
        },
    )

@bibliotecario_required
def emprestimo_criar(request):
    if request.method == "POST":
        form = EmprestimoForm(request.POST)
        if form.is_valid():
            livro_id = form.cleaned_data["livro"].pk

            # A validação é repetida dentro da transação para evitar
            # conceder empréstimos acima do estoque em requisições
            # concorrentes.
            with transaction.atomic():
                livro = Livro.objects.select_for_update().get(pk=livro_id)
                if livro.quantidade_disponivel < 1:
                    form.add_error(
                        "livro",
                        "O último exemplar já foi emprestado. "
                        "Atualize a página e tente novamente.",
                    )
                else:
                    emprestimo = form.save(commit=False)
                    emprestimo.livro = livro
                    emprestimo.save()
                    messages.success(
                        request,
                        "Empréstimo registrado com sucesso.",
                    )
                    return redirect("emprestimos")
    else:
        form = EmprestimoForm(
            initial={
                "data_emprestimo": timezone.localdate(),
                "data_prevista_devolucao": (
                    timezone.localdate() + timezone.timedelta(days=14)
                ),
            }
        )

    return render(
        request,
        "biblioteca/emprestimo_form.html",
        {"form": form},
    )

@bibliotecario_required
def emprestimo_devolver(request, pk):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    with transaction.atomic():
        emprestimo = get_object_or_404(
            Emprestimo.objects.select_for_update(),
            pk=pk,
        )

        if emprestimo.data_devolucao_real is not None:
            messages.info(request, "Este empréstimo já foi devolvido.")
        else:
            emprestimo.data_devolucao_real = timezone.localdate()
            emprestimo.save(update_fields=["data_devolucao_real"])
            messages.success(request, "Devolução registrada com sucesso.")

    return redirect("emprestimos")

class RedefinirSenhaView(PasswordResetView):
    template_name = "biblioteca/password_reset_form.html"
    email_template_name = "biblioteca/password_reset_email.txt"
    subject_template_name = "biblioteca/password_reset_subject.txt"
    success_url = "/senha/redefinida/"

class RedefinirSenhaConcluidaView(PasswordResetDoneView):
    template_name = "biblioteca/password_reset_done.html"

class NovaSenhaView(PasswordResetConfirmView):
    template_name = "biblioteca/password_reset_confirm.html"
    success_url = "/senha/concluida/"

class SenhaAlteradaView(PasswordResetCompleteView):
    template_name = "biblioteca/password_reset_complete.html"
