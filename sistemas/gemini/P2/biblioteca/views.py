from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib import messages
from django.utils import timezone
from .models import Livro, Emprestimo, Perfil
from .forms import RegistroForm, LivroForm, EmprestimoForm

def home(request):
    return render(request, 'biblioteca/home.html')

def registro(request):
    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            login(request, user)
            messages.success(request, 'Cadastro realizado com sucesso! Você está logado como Leitor.')
            return redirect('home')
    else:
        form = RegistroForm()
    return render(request, 'biblioteca/registro.html', {'form': form})

def lista_livros(request):
    query = request.GET.get('q', '')
    if query:
        livros = Livro.objects.filter(titulo__icontains=query) | Livro.objects.filter(autor__icontains=query)
    else:
        livros = Livro.objects.all()
    return render(request, 'biblioteca/lista_livros.html', {'livros': livros, 'query': query})

@login_required
def adicionar_livro(request):
    if not hasattr(request.user, 'perfil') or not request.user.perfil.is_bibliotecario:
        messages.error(request, 'Acesso negado. Apenas bibliotecários podem adicionar livros.')
        return redirect('lista_livros')

    if request.method == 'POST':
        form = LivroForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Livro adicionado com sucesso!')
            return redirect('lista_livros')
    else:
        form = LivroForm()
    return render(request, 'biblioteca/adicionar_livro.html', {'form': form})

@login_required
def editar_livro(request, pk):
    if not hasattr(request.user, 'perfil') or not request.user.perfil.is_bibliotecario:
        messages.error(request, 'Acesso negado.')
        return redirect('lista_livros')

    livro = get_object_or_404(Livro, pk=pk)
    if request.method == 'POST':
        form = LivroForm(request.POST, instance=livro)
        if form.is_valid():
            form.save()
            messages.success(request, 'Livro atualizado com sucesso!')
            return redirect('lista_livros')
    else:
        form = LivroForm(instance=livro)
    return render(request, 'biblioteca/editar_livro.html', {'form': form, 'livro': livro})

@login_required
def remover_livro(request, pk):
    if not hasattr(request.user, 'perfil') or not request.user.perfil.is_bibliotecario:
        messages.error(request, 'Acesso negado.')
        return redirect('lista_livros')

    livro = get_object_or_404(Livro, pk=pk)
    if request.method == 'POST':
        livro.delete()
        messages.success(request, 'Livro removido com sucesso!')
        return redirect('lista_livros')
    return render(request, 'biblioteca/remover_livro.html', {'livro': livro})

@login_required
def meus_emprestimos(request):
    emprestimos = Emprestimo.objects.filter(usuario=request.user).order_by('-data_emprestimo')
    return render(request, 'biblioteca/meus_emprestimos.html', {'emprestimos': emprestimos})

@login_required
def gerenciar_emprestimos(request):
    if not hasattr(request.user, 'perfil') or not request.user.perfil.is_bibliotecario:
        messages.error(request, 'Acesso negado.')
        return redirect('home')

    emprestimos = Emprestimo.objects.all().order_by('-data_emprestimo')
    return render(request, 'biblioteca/gerenciar_emprestimos.html', {'emprestimos': emprestimos})

@login_required
def registrar_emprestimo(request):
    if not hasattr(request.user, 'perfil') or not request.user.perfil.is_bibliotecario:
        messages.error(request, 'Acesso negado.')
        return redirect('home')

    if request.method == 'POST':
        form = EmprestimoForm(request.POST)
        if form.is_valid():
            emprestimo = form.save(commit=False)
            if emprestimo.livro.exemplares_disponiveis() > 0:
                emprestimo.save()
                messages.success(request, 'Empréstimo registrado com sucesso!')
                return redirect('gerenciar_emprestimos')
            else:
                messages.error(request, 'Não há exemplares disponíveis deste livro.')
    else:
        form = EmprestimoForm()
    return render(request, 'biblioteca/registrar_emprestimo.html', {'form': form})

@login_required
def registrar_devolucao(request, pk):
    if not hasattr(request.user, 'perfil') or not request.user.perfil.is_bibliotecario:
        messages.error(request, 'Acesso negado.')
        return redirect('home')

    emprestimo = get_object_or_404(Emprestimo, pk=pk)
    if not emprestimo.data_devolucao_real:
        emprestimo.data_devolucao_real = timezone.now().date()
        emprestimo.save()
        messages.success(request, 'Devolução registrada com sucesso!')
    return redirect('gerenciar_emprestimos')
