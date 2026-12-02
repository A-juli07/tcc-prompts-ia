from datetime import date

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.decorators import method_decorator
from django.views.decorators.http import require_http_methods

from .forms import BookForm, LoanForm
from .models import Book, Loan, UserProfile


def librarian_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect("login")
        profile = getattr(request.user, "profile", None)
        if not profile or profile.role != "bibliotecario":
            messages.error(request, "Acesso restrito a bibliotecários.")
            return redirect("home")
        return view_func(request, *args, **kwargs)

    return wrapper


def home(request):
    books = Book.objects.all().order_by("title")

    if request.user.is_authenticated:
        profile = getattr(request.user, "profile", None)
        role = profile.role if profile else "leitor"
    else:
        role = "visitante"

    if request.user.is_authenticated and role == "bibliotecario":
        overdue_loans = Loan.objects.filter(return_date__isnull=True, due_date__lt=date.today())
        recent_loans = Loan.objects.select_related("user", "book").order_by("-loan_date")[:5]
    elif request.user.is_authenticated:
        overdue_loans = Loan.objects.filter(
            user=request.user,
            return_date__isnull=True,
            due_date__lt=date.today(),
        )
        recent_loans = Loan.objects.filter(user=request.user).select_related("book").order_by("-loan_date")[:5]
    else:
        overdue_loans = []
        recent_loans = []

    ctx = {
        "books": books,
        "role": role,
        "overdue_loans": overdue_loans,
        "recent_loans": recent_loans,
    }
    return render(request, "home.html", ctx)


def register_view(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            profile, _ = UserProfile.objects.get_or_create(user=user)
            profile.role = "leitor"
            profile.save()
            login(request, user)
            messages.success(request, "Cadastro realizado com sucesso.")
            return redirect("home")
    else:
        form = UserCreationForm()

    return render(request, "registration/register.html", {"form": form})


@librarian_required
def book_create(request):
    if request.method == "POST":
        form = BookForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Livro cadastrado com sucesso.")
            return redirect("book_list")
    else:
        form = BookForm()

    return render(request, "books/book_form.html", {"form": form, "title": "Adicionar livro"})


@librarian_required
def book_update(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if request.method == "POST":
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, "Livro atualizado com sucesso.")
            return redirect("book_list")
    else:
        form = BookForm(instance=book)

    return render(request, "books/book_form.html", {"form": form, "title": "Editar livro"})


@librarian_required
def book_delete(request, pk):
    book = get_object_or_404(Book, pk=pk)

    if request.method == "POST":
        book.delete()
        messages.success(request, "Livro removido com sucesso.")
        return redirect("book_list")

    return render(request, "books/book_confirm_delete.html", {"book": book})


def book_list(request):
    books = Book.objects.all().order_by("title")

    if request.user.is_authenticated:
        profile = getattr(request.user, "profile", None)
        role = profile.role if profile else "leitor"
    else:
        role = "visitante"

    if role != "bibliotecario":
        books = [book for book in books if book.available_copies > 0]

    return render(request, "books/book_list.html", {"books": books, "role": role})


@librarian_required
def loan_create(request):
    if request.method == "POST":
        form = LoanForm(request.POST)
        if form.is_valid():
            loan = form.save(commit=False)
            if loan.book.available_copies <= 0:
                form.add_error("book", "Não há exemplares disponíveis para este livro.")
            elif loan.due_date < loan.loan_date:
                form.add_error("due_date", "A data de devolução deve ser maior ou igual à data do empréstimo.")
            else:
                loan.save()
                messages.success(request, "Empréstimo registrado com sucesso.")
                return redirect("loan_list")
    else:
        form = LoanForm()

    return render(request, "loans/loan_form.html", {"form": form, "title": "Registrar empréstimo"})


@librarian_required
def loan_list(request):
    loans = Loan.objects.select_related("user", "book").all().order_by("-loan_date")
    return render(request, "loans/loan_list.html", {"loans": loans})


@login_required
def my_loans(request):
    loans = Loan.objects.filter(user=request.user).select_related("book").order_by("-loan_date")
    return render(request, "loans/my_loans.html", {"loans": loans})


@librarian_required
def loan_return(request, pk):
    loan = get_object_or_404(Loan, pk=pk)

    if request.method == "POST":
        loan.return_date = date.today()
        loan.save()
        messages.success(request, "Devolução registrada com sucesso.")
        return redirect("loan_list")

    return render(request, "loans/loan_return.html", {"loan": loan})
