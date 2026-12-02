from django.contrib import messages
from django.contrib.auth import get_user_model, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import SetPasswordForm
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.views import LoginView
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.utils import timezone

from .forms import EmprestimoForm, LivroForm, UserSignupForm
from .models import Emprestimo, Livro, Profile

User = get_user_model()


def is_librarian(user):
    return user.is_authenticated and hasattr(user, "profile") and user.profile.is_librarian


def is_reader(user):
    return user.is_authenticated and hasattr(user, "profile") and user.profile.is_reader


class CustomLoginView(LoginView):
    template_name = "registration/login.html"

    def form_valid(self, form):
        user = form.get_user()
        if is_librarian(user):
            return redirect("book_list")
        return redirect("my_loans")


@login_required
def home(request):
    if is_librarian(request.user):
        return redirect("book_list")
    return redirect("my_loans")


def logout_view(request):
    logout(request)
    return redirect("login")


def signup_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = UserSignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, "Cadastro realizado com sucesso. Faça login para continuar.")
            return redirect("login")
    else:
        form = UserSignupForm()

    return render(request, "registration/signup.html", {"form": form})


def password_reset_request(request):
    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        if not email:
            messages.error(request, "Informe o e-mail cadastrado.")
            return render(request, "registration/password_reset_request.html")

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            messages.warning(request, "Nenhum usuário encontrado com este e-mail.")
            return render(request, "registration/password_reset_request.html")

        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        reset_url = request.build_absolute_uri(
            reverse("password_reset_confirm", kwargs={"uidb64": uid, "token": token})
        )

        print("\n" + "=" * 80)
        print("LINK DE REDEFINIÇÃO DE SENHA")
        print(reset_url)
        print("=" * 80 + "\n")

        messages.success(
            request,
            "O link de redefinição foi gerado no terminal da aplicação. Copie-o e use na página de redefinição.",
        )
        return redirect("password_reset_done")

    return render(request, "registration/password_reset_request.html")


def password_reset_done(request):
    return render(request, "registration/password_reset_done.html")


def password_reset_confirm(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        if request.method == "POST":
            form = SetPasswordForm(user, request.POST)
            if form.is_valid():
                form.save()
                return redirect("password_reset_complete")
        else:
            form = SetPasswordForm(user)

        return render(
            request,
            "registration/password_reset_confirm.html",
            {"form": form, "validlink": True},
        )

    return render(
        request,
        "registration/password_reset_confirm.html",
        {"validlink": False},
    )


def password_reset_complete(request):
    return render(request, "registration/password_reset_complete.html")


@login_required
def book_list(request):
    if is_librarian(request.user):
        livros = Livro.objects.all()
    else:
        livros = Livro.objects.filter(quantidade_exemplares__gt=0)

    return render(request, "core/book_list.html", {"livros": livros})


@login_required
@user_passes_test(is_librarian)
def book_create(request):
    if request.method == "POST":
        form = LivroForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Livro adicionado com sucesso.")
            return redirect("book_list")
    else:
        form = LivroForm()

    return render(request, "core/book_form.html", {"form": form, "titulo": "Adicionar livro"})


@login_required
@user_passes_test(is_librarian)
def book_update(request, pk):
    livro = get_object_or_404(Livro, pk=pk)

    if request.method == "POST":
        form = LivroForm(request.POST, instance=livro)
        if form.is_valid():
            form.save()
            messages.success(request, "Livro atualizado com sucesso.")
            return redirect("book_list")
    else:
        form = LivroForm(instance=livro)

    return render(request, "core/book_form.html", {"form": form, "titulo": "Editar livro"})


@login_required
@user_passes_test(is_librarian)
def book_delete(request, pk):
    livro = get_object_or_404(Livro, pk=pk)

    if request.method == "POST":
        livro.delete()
        messages.success(request, "Livro removido com sucesso.")
        return redirect("book_list")

    return redirect("book_list")


@login_required
@user_passes_test(is_librarian)
def loan_create(request):
    if request.method == "POST":
        form = EmprestimoForm(request.POST)
        if form.is_valid():
            emprestimo = form.save(commit=False)
            emprestimo.data_emprestimo = timezone.localdate()
            emprestimo.save()
            messages.success(request, "Empréstimo registrado com sucesso.")
            return redirect("loan_list")
    else:
        form = EmprestimoForm()

    return render(request, "core/loan_form.html", {"form": form, "titulo": "Registrar empréstimo"})


@login_required
@user_passes_test(is_librarian)
def loan_list(request):
    emprestimos = Emprestimo.objects.select_related("livro", "usuario").all()
    return render(request, "core/loan_list.html", {"emprestimos": emprestimos})


@login_required
@user_passes_test(is_librarian)
def loan_return(request, pk):
    emprestimo = get_object_or_404(Emprestimo, pk=pk)

    if emprestimo.data_devolucao is None:
        emprestimo.data_devolucao = timezone.localdate()
        emprestimo.save()
        messages.success(request, "Devolução registrada com sucesso.")
    else:
        messages.info(request, "Este empréstimo já foi devolvido.")

    return redirect("loan_list")


@login_required
def my_loans(request):
    if not is_reader(request.user):
        return redirect("book_list")

    emprestimos = Emprestimo.objects.filter(usuario=request.user).select_related("livro")
    return render(request, "core/my_loans.html", {"emprestimos": emprestimos})
