from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.utils import timezone
from .models import Livro, Emprestimo, PerfilUsuario
from .forms import RegistroUsuarioForm, LivroForm, EmprestimoForm

def registro(request):
    if request.method == 'POST':
        form = RegistroUsuarioForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            PerfilUsuario.objects.create(user=user, tipo='leitor')
            messages.success(request, 'Cadastro realizado com sucesso! Faça login.')
            return redirect('login')
    else:
        form = RegistroUsuarioForm()
    return render(request, 'biblioteca/registro.html', {'form': form})

@login_required
def dashboard(request):
    perfil = getattr(request.user, 'perfilusuario', None)
    is_bibliotecario = perfil and perfil.tipo == 'bibliotecario'

    if is_bibliotecario:
        livros = Livro.objects.all()
        emprestimos = Emprestimo.objects.all()
        atrasados = [e for e in emprestimos if e.esta_atrasado and not e.data_devolucao]
        context = {
            'is_bibliotecario': True,
            'livros': livros,
            'emprestimos': emprestimos,
            'atrasados': atrasados,
        }
    else:
        emprestimos = Emprestimo.objects.filter(usuario=request.user)
        livros = Livro.objects.all()
        context = {
            'is_bibliotecario': False,
            'livros': livros,
            'emprestimos': emprestimos,
        }
    return render(request, 'biblioteca/dashboard.html', context)

@login_required
def adicionar_livro(request):
    if request.user.perfilusuario.tipo != 'bibliotecario':
        return redirect('dashboard')
    if request.method == 'POST':
        form = LivroForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Livro adicionado com sucesso!')
            return redirect('dashboard')
    else:
        form = LivroForm()
    return render(request, 'biblioteca/form_livro.html', {'form': form, 'titulo': 'Adicionar Livro'})

@login_required
def editar_livro(request, pk):
    if request.user.perfilusuario.tipo != 'bibliotecario':
        return redirect('dashboard')
    livro = get_object_or_404(Livro, pk=pk)
    if request.method == 'POST':
        form = LivroForm(request.POST, instance=livro)
        if form.is_valid():
            form.save()
            messages.success(request, 'Livro atualizado com sucesso!')
            return redirect('dashboard')
    else:
        form = LivroForm(instance=livro)
    return render(request, 'biblioteca/form_livro.html', {'form': form, 'titulo': 'Editar Livro'})

@login_required
def remover_livro(request, pk):
    if request.user.perfilusuario.tipo != 'bibliotecario':
        return redirect('dashboard')
    livro = get_object_or_404(Livro, pk=pk)
    livro.delete()
    messages.success(request, 'Livro removido com sucesso!')
    return redirect('dashboard')

@login_required
def registrar_emprestimo(request):
    if request.user.perfilusuario.tipo != 'bibliotecario':
        return redirect('dashboard')
    if request.method == 'POST':
        form = EmprestimoForm(request.POST)
        if form.is_valid():
            emp = form.save(commit=False)
            livro = emp.livro
            emprestimos_ativos = Emprestimo.objects.filter(livro=livro, data_devolucao__isnull=True).count()
            if emprestimos_ativos < livro.quantidade_exemplares:
                emp.save()
                messages.success(request, 'Empréstimo registrado com sucesso!')
                return redirect('dashboard')
            else:
                messages.error(request, 'Não há exemplares disponíveis deste livro.')
    else:
        form = EmprestimoForm()
    return render(request, 'biblioteca/form_emprestimo.html', {'form': form})

@login_required
def registrar_devolucao(request, pk):
    if request.user.perfilusuario.tipo != 'bibliotecario':
        return redirect('dashboard')
    emprestimo = get_object_or_404(Emprestimo, pk=pk)
    if not emprestimo.data_devolucao:
        emprestimo.data_devolucao = timezone.now().date()
        emprestimo.save()
        messages.success(request, 'Devolução registrada com sucesso!')
    return redirect('dashboard')
