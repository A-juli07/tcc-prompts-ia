from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import ProtectedError, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import CadastroForm, EmprestimoForm, LivroForm
from .models import Emprestimo, Livro
from .permissions import bibliotecario_requerido, eh_bibliotecario

STATUS_OPCOES = [
    ("todos", "Todos"),
    ("ativos", "Em andamento"),
    ("atrasados", "Em atraso"),
    ("devolvidos", "Devolvidos"),
]


# ---------------------------------------------------------------- Início / contas

def inicio(request):
    if request.user.is_authenticated:
        return redirect("livro_lista")
    return redirect("login")


def cadastro(request):
    if request.user.is_authenticated:
        return redirect("livro_lista")

    if request.method == "POST":
        form = CadastroForm(request.POST)
        if form.is_valid():
            # O perfil de leitor é atribuído automaticamente (ver signals.py).
            form.save()
            messages.success(
                request, "Cadastro realizado com sucesso! Faça login para continuar."
            )
            return redirect("login")
    else:
        form = CadastroForm()
    return render(request, "biblioteca/cadastro.html", {"form": form})


# ------------------------------------------------------------------------ Livros

@login_required
def livro_lista(request):
    termo = request.GET.get("q", "").strip()
    livros = Livro.objects.com_disponibilidade()

    # Leitores consultam apenas os livros que possuem exemplares disponíveis.
    if not eh_bibliotecario(request.user):
        livros = livros.filter(copias_disponiveis__gt=0)

    if termo:
        livros = livros.filter(
            Q(titulo__icontains=termo)
            | Q(autor__icontains=termo)
            | Q(isbn__icontains=termo)
        )

    return render(
        request, "biblioteca/livro_lista.html", {"livros": livros, "termo": termo}
    )


@bibliotecario_requerido
def livro_criar(request):
    if request.method == "POST":
        form = LivroForm(request.POST)
        if form.is_valid():
            livro = form.save()
            messages.success(request, f"Livro “{livro.titulo}” cadastrado com sucesso.")
            return redirect("livro_lista")
    else:
        form = LivroForm()
    return render(
        request,
        "biblioteca/formulario.html",
        {
            "form": form,
            "titulo_pagina": "Adicionar livro",
            "texto_botao": "Salvar livro",
            "url_cancelar": "livro_lista",
        },
    )


@bibliotecario_requerido
def livro_editar(request, pk):
    livro = get_object_or_404(Livro, pk=pk)
    if request.method == "POST":
        form = LivroForm(request.POST, instance=livro)
        if form.is_valid():
            livro = form.save()
            messages.success(request, f"Livro “{livro.titulo}” atualizado com sucesso.")
            return redirect("livro_lista")
    else:
        form = LivroForm(instance=livro)
    return render(
        request,
        "biblioteca/formulario.html",
        {
            "form": form,
            "titulo_pagina": f"Editar livro: {livro.titulo}",
            "texto_botao": "Salvar alterações",
            "url_cancelar": "livro_lista",
        },
    )


@bibliotecario_requerido
def livro_remover(request, pk):
    livro = get_object_or_404(Livro, pk=pk)
    tem_historico = livro.emprestimos.exists()

    if request.method == "POST":
        try:
            livro.delete()
        except ProtectedError:
            messages.error(
                request,
                "Não é possível remover este livro porque há empréstimos "
                "registrados para ele. Para retirá-lo do acervo, altere a "
                "quantidade de exemplares para 0.",
            )
        else:
            messages.success(request, f"Livro “{livro.titulo}” removido com sucesso.")
        return redirect("livro_lista")

    return render(
        request,
        "biblioteca/livro_confirmar_remocao.html",
        {"livro": livro, "tem_historico": tem_historico},
    )


# -------------------------------------------------------------------- Empréstimos

def _filtrar_por_status(queryset, status):
    if status == "ativos":
        return queryset.ativos()
    if status == "atrasados":
        return queryset.atrasados()
    if status == "devolvidos":
        return queryset.devolvidos()
    return queryset


def _status_valido(request):
    status = request.GET.get("status", "todos")
    return status if status in dict(STATUS_OPCOES) else "todos"


@bibliotecario_requerido
def emprestimo_lista(request):
    status = _status_valido(request)
    base = Emprestimo.objects.select_related("livro", "usuario")
    emprestimos = _filtrar_por_status(base, status)
    return render(
        request,
        "biblioteca/emprestimo_lista.html",
        {
            "emprestimos": emprestimos,
            "status": status,
            "opcoes_status": STATUS_OPCOES,
            "titulo_pagina": "Empréstimos",
            "modo_gestao": True,
            "url_nome": "emprestimo_lista",
            "total_atrasados": Emprestimo.objects.atrasados().count(),
        },
    )


@login_required
def meus_emprestimos(request):
    status = _status_valido(request)
    base = Emprestimo.objects.select_related("livro", "usuario").filter(
        usuario=request.user
    )
    emprestimos = _filtrar_por_status(base, status)
    return render(
        request,
        "biblioteca/emprestimo_lista.html",
        {
            "emprestimos": emprestimos,
            "status": status,
            "opcoes_status": STATUS_OPCOES,
            "titulo_pagina": "Meus empréstimos",
            "modo_gestao": False,
            "url_nome": "meus_emprestimos",
            "total_atrasados": Emprestimo.objects.atrasados()
            .filter(usuario=request.user)
            .count(),
        },
    )


@bibliotecario_requerido
def emprestimo_criar(request):
    if request.method == "POST":
        form = EmprestimoForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                # Revalida a disponibilidade dentro da transação.
                livro = Livro.objects.select_for_update().get(
                    pk=form.cleaned_data["livro"].pk
                )
                if livro.exemplares_disponiveis < 1:
                    form.add_error("livro", "Não há exemplares disponíveis deste livro.")
                else:
                    emprestimo = form.save()
                    messages.success(
                        request,
                        f"Empréstimo de “{livro.titulo}” registrado para "
                        f"{emprestimo.usuario.username}.",
                    )
                    return redirect("emprestimo_lista")
    else:
        form = EmprestimoForm(initial={"livro": request.GET.get("livro")})
    return render(
        request,
        "biblioteca/formulario.html",
        {
            "form": form,
            "titulo_pagina": "Registrar empréstimo",
            "texto_botao": "Registrar empréstimo",
            "url_cancelar": "emprestimo_lista",
        },
    )


@bibliotecario_requerido
@require_POST
def emprestimo_devolver(request, pk):
    emprestimo = get_object_or_404(
        Emprestimo.objects.select_related("livro", "usuario"), pk=pk
    )
    if emprestimo.devolvido:
        messages.warning(request, "Este empréstimo já havia sido devolvido.")
    else:
        emprestimo.data_devolucao = timezone.localdate()
        emprestimo.save(update_fields=["data_devolucao"])
        messages.success(
            request, f"Devolução de “{emprestimo.livro.titulo}” registrada com sucesso."
        )
    return redirect("emprestimo_lista")
