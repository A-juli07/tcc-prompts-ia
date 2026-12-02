from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.decorators import bibliotecario_required

from .forms import EmprestimoForm, LivroForm
from .models import Emprestimo, Livro


# ---------------------------------------------------------------- Livros
@login_required
def livro_list(request):
    q = request.GET.get("q", "").strip()
    livros = Livro.objects.com_disponibilidade()

    if q:
        livros = livros.filter(
            Q(titulo__icontains=q)
            | Q(autor__icontains=q)
            | Q(isbn__icontains=q.replace("-", "").replace(" ", ""))
        )

    # Leitores só enxergam livros que têm exemplares disponíveis.
    if not request.user.is_bibliotecario:
        livros = livros.filter(qtd_disponivel__gt=0)

    page_obj = Paginator(livros, 15).get_page(request.GET.get("page"))
    contexto = {
        "page_obj": page_obj,
        "q": q,
        "qs_extra": urlencode({"q": q}) if q else "",
    }
    return render(request, "livros/livro_list.html", contexto)


@bibliotecario_required
def livro_create(request):
    form = LivroForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        livro = form.save()
        messages.success(request, f"Livro “{livro.titulo}” adicionado com sucesso.")
        return redirect("livro_list")
    return render(
        request, "livros/livro_form.html", {"form": form, "titulo_pagina": "Adicionar livro"}
    )


@bibliotecario_required
def livro_update(request, pk):
    livro = get_object_or_404(Livro, pk=pk)
    form = LivroForm(request.POST or None, instance=livro)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"Livro “{livro.titulo}” atualizado com sucesso.")
        return redirect("livro_list")
    return render(
        request,
        "livros/livro_form.html",
        {"form": form, "titulo_pagina": f"Editar livro: {livro.titulo}"},
    )


@bibliotecario_required
def livro_delete(request, pk):
    livro = get_object_or_404(Livro, pk=pk)
    ativos = livro.emprestimos_ativos()

    if request.method == "POST":
        if ativos:
            messages.error(
                request,
                "Não é possível remover o livro: há exemplares emprestados e não devolvidos.",
            )
            return redirect("livro_list")
        titulo = livro.titulo
        livro.delete()
        messages.success(request, f"Livro “{titulo}” removido com sucesso.")
        return redirect("livro_list")

    return render(
        request, "livros/livro_confirm_delete.html", {"livro": livro, "ativos": ativos}
    )


# ----------------------------------------------------------- Empréstimos
@login_required
def emprestimo_list(request):
    base = Emprestimo.objects.select_related("livro", "usuario")
    if not request.user.is_bibliotecario:
        base = base.filter(usuario=request.user)

    hoje = timezone.localdate()
    filtros = {
        "ativos": Q(data_devolucao__isnull=True),
        "atrasados": Q(data_devolucao__isnull=True, data_prevista_devolucao__lt=hoje),
        "devolvidos": Q(data_devolucao__isnull=False),
    }
    status = request.GET.get("status", "")
    emprestimos = base.filter(filtros[status]) if status in filtros else base
    if status not in filtros:
        status = ""

    page_obj = Paginator(emprestimos, 15).get_page(request.GET.get("page"))
    contexto = {
        "page_obj": page_obj,
        "status": status,
        "total_atrasados": base.filter(filtros["atrasados"]).count(),
        "qs_extra": urlencode({"status": status}) if status else "",
    }
    return render(request, "livros/emprestimo_list.html", contexto)


@bibliotecario_required
def emprestimo_create(request):
    form = EmprestimoForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            emprestimo = form.save()
        messages.success(
            request,
            f"Empréstimo de “{emprestimo.livro.titulo}” para {emprestimo.usuario} registrado.",
        )
        return redirect("emprestimo_list")
    return render(request, "livros/emprestimo_form.html", {"form": form})


@bibliotecario_required
@require_POST
def emprestimo_devolver(request, pk):
    emprestimo = get_object_or_404(Emprestimo, pk=pk)
    if emprestimo.ativo:
        emprestimo.data_devolucao = timezone.localdate()
        emprestimo.save(update_fields=["data_devolucao"])
        messages.success(
            request, f"Devolução de “{emprestimo.livro.titulo}” registrada com sucesso."
        )
    else:
        messages.info(request, "Este empréstimo já havia sido devolvido.")
    return redirect("emprestimo_list")
