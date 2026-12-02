from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import ProtectedError, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import CadastroForm, EmprestimoForm, LivroForm
from .models import Emprestimo, Livro
from .permissoes import bibliotecario_required, usuario_eh_bibliotecario

POR_PAGINA = 15


def _paginar(request, queryset):
    page_obj = Paginator(queryset, POR_PAGINA).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    return page_obj, params.urlencode()


def home(request):
    return redirect("livros_lista")


# --------------------------------------------------------------------------
# Cadastro de usuários (perfil sempre "leitor")
# --------------------------------------------------------------------------
def cadastro(request):
    if request.user.is_authenticated:
        return redirect("livros_lista")
    form = CadastroForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()  # o perfil "leitor" é criado automaticamente (signal)
        messages.success(request, "Cadastro realizado! Faça login para continuar.")
        return redirect("login")
    return render(request, "biblioteca/cadastro.html", {"form": form})


# --------------------------------------------------------------------------
# Livros
# --------------------------------------------------------------------------
@login_required
def livros_lista(request):
    eh_bibliotecario = usuario_eh_bibliotecario(request.user)
    livros = Livro.objects.com_disponibilidade()
    if not eh_bibliotecario:
        livros = livros.filter(qtd_disponivel__gt=0)

    q = request.GET.get("q", "").strip()
    if q:
        livros = livros.filter(
            Q(titulo__icontains=q) | Q(autor__icontains=q) | Q(isbn__icontains=q)
        )

    page_obj, querystring = _paginar(request, livros)
    return render(
        request,
        "biblioteca/livros_lista.html",
        {
            "page_obj": page_obj,
            "querystring": querystring,
            "q": q,
            "eh_bibliotecario": eh_bibliotecario,
        },
    )


@bibliotecario_required
def livro_criar(request):
    form = LivroForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        livro = form.save()
        messages.success(request, f"Livro “{livro.titulo}” adicionado com sucesso.")
        return redirect("livros_lista")
    return render(
        request,
        "biblioteca/livro_form.html",
        {"form": form, "titulo_pagina": "Novo livro"},
    )


@bibliotecario_required
def livro_editar(request, pk):
    livro = get_object_or_404(Livro, pk=pk)
    form = LivroForm(request.POST or None, instance=livro)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"Livro “{livro.titulo}” atualizado com sucesso.")
        return redirect("livros_lista")
    return render(
        request,
        "biblioteca/livro_form.html",
        {"form": form, "titulo_pagina": f"Editar livro: {livro.titulo}"},
    )


@bibliotecario_required
def livro_excluir(request, pk):
    livro = get_object_or_404(Livro, pk=pk)
    if request.method == "POST":
        titulo = livro.titulo
        try:
            livro.delete()
        except ProtectedError:
            messages.error(
                request,
                f"Não é possível remover “{titulo}”: o livro possui empréstimos registrados.",
            )
        else:
            messages.success(request, f"Livro “{titulo}” removido.")
        return redirect("livros_lista")
    return render(request, "biblioteca/livro_confirmar_exclusao.html", {"livro": livro})


# --------------------------------------------------------------------------
# Empréstimos
# --------------------------------------------------------------------------
@login_required
def emprestimos_lista(request):
    """Bibliotecário vê todos os empréstimos; leitor vê apenas os próprios."""
    eh_bibliotecario = usuario_eh_bibliotecario(request.user)

    base = Emprestimo.objects.select_related("livro", "usuario")
    if not eh_bibliotecario:
        base = base.filter(usuario=request.user)

    total_atrasados = base.atrasados().count()

    emprestimos = base
    status = request.GET.get("status", "")
    if status == "ativos":
        emprestimos = emprestimos.ativos()
    elif status == "atrasados":
        emprestimos = emprestimos.atrasados()
    elif status == "devolvidos":
        emprestimos = emprestimos.devolvidos()

    q = request.GET.get("q", "").strip()
    if q:
        filtro = Q(livro__titulo__icontains=q)
        if eh_bibliotecario:
            filtro |= Q(usuario__username__icontains=q)
        emprestimos = emprestimos.filter(filtro)

    page_obj, querystring = _paginar(request, emprestimos)
    return render(
        request,
        "biblioteca/emprestimos_lista.html",
        {
            "page_obj": page_obj,
            "querystring": querystring,
            "q": q,
            "status": status,
            "total_atrasados": total_atrasados,
            "eh_bibliotecario": eh_bibliotecario,
            "titulo_pagina": "Empréstimos" if eh_bibliotecario else "Meus empréstimos",
        },
    )


@bibliotecario_required
def emprestimo_criar(request):
    form = EmprestimoForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            # Revalida a disponibilidade com o livro bloqueado (evita corrida).
            livro = Livro.objects.select_for_update().get(
                pk=form.cleaned_data["livro"].pk
            )
            if livro.exemplares_disponiveis() > 0:
                emprestimo = form.save()
                messages.success(
                    request,
                    f"Empréstimo de “{emprestimo.livro.titulo}” para "
                    f"{emprestimo.usuario.username} registrado.",
                )
                return redirect("emprestimos")
        form.add_error("livro", "Não há exemplares disponíveis deste livro.")
    return render(request, "biblioteca/emprestimo_form.html", {"form": form})


@bibliotecario_required
@require_POST
def emprestimo_devolver(request, pk):
    with transaction.atomic():
        emprestimo = get_object_or_404(
            Emprestimo.objects.select_for_update().select_related("livro"), pk=pk
        )
        if emprestimo.devolvido:
            messages.info(request, "Este empréstimo já havia sido devolvido.")
        else:
            emprestimo.registrar_devolucao()
            messages.success(
                request, f"Devolução de “{emprestimo.livro.titulo}” registrada."
            )
    return redirect("emprestimos")
