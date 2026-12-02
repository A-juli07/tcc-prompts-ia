from django.contrib.auth import login
from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from .forms import CadastroForm
from .models import Perfil


@require_http_methods(["GET", "POST"])
def cadastro(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = CadastroForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.email = form.cleaned_data["email"]
            user.save()
            # Todo usuário cadastrado pela página pública é Leitor.
            Perfil.objects.create(usuario=user, tipo=Perfil.LEITOR)
            login(request, user)
            messages.success(request, "Cadastro realizado com sucesso!")
            return redirect("home")
    else:
        form = CadastroForm()

    return render(request, "contas/cadastro.html", {"form": form})
