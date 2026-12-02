from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import CadastroForm, LivroForm, EmprestimoForm
from .models import Perfil, Livro, Emprestimo

def e_bibliotecario(usuario):
    if not usuario.is_authenticated:
        return False
    perfil, _ = Perfil.objects.get_or_create(usuario=usuario)
    return perfil.tipo == Perfil.BIBLIOTECARIO

def bibliotecario_obrigatorio(view):
    @login_required
    def protegida(request, *args, **kwargs):
        if not e_bibliotecario(request.user):
            return HttpResponseForbidden(
                "Acesso permitido somente a bibliotecários."
            )
        return view(request, *args, **kwargs)

    protegida.__name__ = view.__name__
    return protegida

def inicio(request):
    if request.user.is_authenticated:
        return redirect("livros")
    return render(request, "biblioteca/inicio.html")

def cadastro(request):
    if request.user.is_authenticated:
        return redirect("livros")

    if request.method == "POST":
        form = CadastroForm(request.POST)
        if form.is_valid():
            usuario = form.save()
            Perfil.objects.update_or_create(
                usuario=usuario,
                defaults={"tipo": Perfil.LEITOR},
            )
            login(request, usuario)
            messages.success(
                request,
                "Cadastro realizado. Bem-vindo à biblioteca!",
            )
            return redirect("livros")
    else:
        form = CadastroForm()

    return render(
        request,
        "biblioteca/cadastro.html",
        {"form": form},
    )

@login_required
@require_POST
def sair(request):
    logout(request)
    messages.success(request, "Você saiu do sistema.")
    return redirect("login")

@login_required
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
        {"livros": lista, "consulta": consulta},
    )

@bibliotecario_obrigatorio
def livro_novo(request):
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
        {"form": form, "titulo_pagina": "Cadastrar livro"},
    )

@bibliotecario_obrigatorio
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
        {"form": form, "titulo_pagina": "Editar livro"},
    )

@bibliotecario_obrigatorio
def livro_excluir(request, pk):
    livro = get_object_or_404(Livro, pk=pk)

    if request.method == "POST":
        if livro.emprestados:
            messages.error(
                request,
                "Não é possível excluir um livro com empréstimos ativos.",
            )
            return redirect("livros")

        try:
            livro.delete()
            messages.success(request, "Livro excluído.")
        except Exception:
            messages.error(
                request,
                "Não foi possível excluir este livro porque há "
                "registros de empréstimo associados a ele.",
            )
        return redirect("livros")

    return render(
        request,
        "biblioteca/livro_confirmar_exclusao.html",
        {"livro": livro},
    )

@login_required
def emprestimos(request):
    if e_bibliotecario(request.user):
        registros = Emprestimo.objects.select_related(
            "livro", "usuario"
        ).all()
    else:
        registros = Emprestimo.objects.select_related(
            "livro", "usuario"
        ).filter(usuario=request.user)

    return render(
        request,
        "biblioteca/emprestimos.html",
        {"emprestimos": registros},
    )

@bibliotecario_obrigatorio
def emprestimo_novo(request):
    if request.method == "POST":
        form = EmprestimoForm(request.POST)
        if form.is_valid():
            livro_id = form.cleaned_data["livro"].pk

            with transaction.atomic():
                livro = Livro.objects.select_for_update().get(
                    pk=livro_id
                )
                if livro.disponiveis < 1:
                    form.add_error(
                        "livro",
                        "Não há exemplares disponíveis.",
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
                    timezone.localdate() + timedelta(days=14)
                ),
            }
        )

    return render(
        request,
        "biblioteca/emprestimo_form.html",
        {"form": form},
    )

@bibliotecario_obrigatorio
def emprestimo_devolver(request, pk):
    emprestimo = get_object_or_404(
        Emprestimo.objects.select_related("livro", "usuario"),
        pk=pk,
    )

    if request.method == "POST":
        if emprestimo.data_devolucao is None:
            emprestimo.data_devolucao = timezone.localdate()
            emprestimo.save(update_fields=["data_devolucao"])
            messages.success(request, "Devolução registrada.")
        else:
            messages.info(request, "Este empréstimo já foi devolvido.")

        return redirect("emprestimos")

    return render(
        request,
        "biblioteca/devolucao_confirmar.html",
        {"emprestimo": emprestimo},
    )
