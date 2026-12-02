from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, SetPasswordForm
from django.contrib.auth.tokens import default_token_generator
from django.core.signing import TimestampSigner
from django.shortcuts import redirect, render
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.urls import reverse

from .forms import (
    EmprestimoForm,
    LivroForm,
    PasswordResetRequestForm,
    SetPasswordForm as BibliotecaSetPasswordForm,
    UsuarioRegistrationForm,
)
from .models import Emprestimo, Livro, Usuario


def home(request):
    livros = Livro.objects.all()
    context = {"livros": livros}
    return render(request, "biblioteca/home.html", context)


def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = UsuarioRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Cadastro realizado com sucesso.")
            return redirect("dashboard")
    else:
        form = UsuarioRegistrationForm()
    return render(request, "biblioteca/register.html", {"form": form})


def user_login(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get("username")
            password = form.cleaned_data.get("password")
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect("dashboard")
    else:
        form = AuthenticationForm()
    return render(request, "biblioteca/login.html", {"form": form})


def logout_view(request):
    logout(request)
    messages.info(request, "Você saiu do sistema.")
    return redirect("home")


def password_reset_request(request):
    if request.method == "POST":
        form = PasswordResetRequestForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data["email"]
            try:
                user = Usuario.objects.get(email=email)
            except Usuario.DoesNotExist:
                messages.warning(request, "Nenhum usuário foi encontrado com este e-mail.")
                return redirect("password_reset_request")

            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            reset_url = request.build_absolute_uri(
                reverse("password_reset_confirm", args=[uid, token])
            )

            print("\n" + "=" * 80)
            print("LINK DE REDEFINIÇÃO DE SENHA")
            print(f"Usuário: {user.username}")
            print(f"URL: {reset_url}")
            print("=" * 80 + "\n")

            messages.success(
                request,
                "O link de redefinição foi exibido no terminal do servidor. Use-o para redefinir a senha."
            )
            return redirect("login")
    else:
        form = PasswordResetRequestForm()

    return render(request, "biblioteca/password_reset.html", {"form": form})


def password_reset_confirm(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = Usuario.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, Usuario.DoesNotExist):
        user = None

    if user is None or not default_token_generator.check_token(user, token):
        messages.error(request, "Link de redefinição inválido ou expirado.")
        return redirect("password_reset_request")

    if request.method == "POST":
        form = BibliotecaSetPasswordForm(user=user, data=request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Senha redefinida com sucesso.")
            return redirect("login")
    else:
        form = BibliotecaSetPasswordForm(user=user)

    return render(request, "biblioteca/password_reset_confirm.html", {"form": form})


@login_required
def dashboard(request):
    if request.user.is_librarian:
        total_livros = Livro.objects.count()
        total_emprestimos = Emprestimo.objects.count()
        atrasados = Emprestimo.objects.filter(data_devolucao__isnull=True).exclude(
            data_prevista_devolucao__gte=request.user.date_joined
        ) if False else Emprestimo.objects.filter(
            data_devolucao__isnull=True,
            data_prevista_devolucao__lt=request.user.date_joined
        ) if False else Emprestimo.objects.filter(
            data_devolucao__isnull=True
        )

        atrasados = Emprestimo.objects.filter(
            data_devolucao__isnull=True,
            data_prevista_devolucao__lt=__import__("django.utils.timezone").utils.timezone.now().date()
        )

        context = {
            "total_livros": total_livros,
            "total_emprestimos": total_emprestimos,
            "atrasados": atrasados.count(),
            "livros": Livro.objects.all()[:5],
        }
    else:
        context = {
            "livros_disponiveis": [livro for livro in Livro.objects.all() if livro.exemplares_disponiveis > 0],
            "meus_emprestimos": Emprestimo.objects.filter(usuario=request.user).select_related("livro")[:10],
        }

    return render(request, "biblioteca/dashboard.html", context)


@login_required
def livro_list(request):
    if not request.user.is_librarian:
        return redirect("dashboard")

    livros = Livro.objects.all()
    return render(request, "biblioteca/livro_list.html", {"livros": livros})


@login_required
def livro_novo(request):
    if not request.user.is_librarian:
        return redirect("dashboard")

    if request.method == "POST":
        form = LivroForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Livro cadastrado com sucesso.")
            return redirect("livro_list")
    else:
        form = LivroForm()

    return render(request, "biblioteca/livro_form.html", {"form": form, "titulo": "Novo livro"})


@login_required
def livro_editar(request, pk):
    if not request.user.is_librarian:
        return redirect("dashboard")

    livro = Livro.objects.get(pk=pk)

    if request.method == "POST":
        form = LivroForm(request.POST, instance=livro)
        if form.is_valid():
            form.save()
            messages.success(request, "Livro atualizado com sucesso.")
            return redirect("livro_list")
    else:
        form = LivroForm(instance=livro)

    return render(request, "biblioteca/livro_form.html", {"form": form, "titulo": "Editar livro"})


@login_required
def livro_remover(request, pk):
    if not request.user.is_librarian:
        return redirect("dashboard")

    livro = Livro.objects.get(pk=pk)
    livro.delete()
    messages.success(request, "Livro removido com sucesso.")
    return redirect("livro_list")


@login_required
def emprestimo_list(request):
    if not request.user.is_librarian:
        return redirect("dashboard")

    emprestimos = Emprestimo.objects.select_related("usuario", "livro").all()
    return render(request, "biblioteca/emprestimo_list.html", {"emprestimos": emprestimos})


@login_required
def emprestimo_novo(request):
    if not request.user.is_librarian:
        return redirect("dashboard")

    if request.method == "POST":
        form = EmprestimoForm(request.POST)
        if form.is_valid():
            emprestimo = form.save(commit=False)
            livro = emprestimo.livro
            usuario = emprestimo.usuario
            ativo = Emprestimo.objects.filter(
                livro=livro,
                data_devolucao__isnull=True
            ).count()

            if ativo >= livro.quantidade:
                messages.error(request, "Não há exemplares disponíveis para este livro.")
                return render(request, "biblioteca/emprestimo_form.html", {"form": form, "titulo": "Novo empréstimo"})
            emprestimo.save()
            messages.success(request, "Empréstimo registrado com sucesso.")
            return redirect("emprestimo_list")
    else:
        form = EmprestimoForm()

    return render(request, "biblioteca/emprestimo_form.html", {"form": form, "titulo": "Novo empréstimo"})


@login_required
def emprestimo_devolver(request, pk):
    if not request.user.is_librarian:
        return redirect("dashboard")

    emprestimo = Emprestimo.objects.get(pk=pk)
    emprestimo.data_devolucao = __import__("django.utils.timezone").utils.timezone.now().date()
    emprestimo.save()
    messages.success(request, "Devolução registrada com sucesso.")
    return redirect("emprestimo_list")


@login_required
def meus_emprestimos(request):
    if request.user.is_librarian:
        return redirect("emprestimo_list")

    emprestimos = Emprestimo.objects.filter(usuario=request.user).select_related("livro").all()
    return render(request, "biblioteca/meus_emprestimos.html", {"emprestimos": emprestimos})
