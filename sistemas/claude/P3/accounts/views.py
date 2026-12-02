from django.contrib import messages
from django.contrib.auth import login
from django.shortcuts import redirect, render

from .forms import CadastroForm


def cadastro(request):
    if request.user.is_authenticated:
        return redirect("livro_list")

    if request.method == "POST":
        form = CadastroForm(request.POST)
        if form.is_valid():
            usuario = form.save()
            login(request, usuario)
            messages.success(request, "Cadastro realizado com sucesso. Bem-vindo(a)!")
            return redirect("livro_list")
    else:
        form = CadastroForm()

    return render(request, "accounts/cadastro.html", {"form": form})
