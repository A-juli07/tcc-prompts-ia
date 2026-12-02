from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.utils import timezone
from .models import Livro, Emprestimo, Perfil
from .forms import RegistroForm, LivroForm, EmprestimoForm

def registro_view(request):
    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = RegistroForm()
    return render(request, 'core/registro.html', {'form': form})

@login_required
def dashboard_view(request):
    user = request.user
    perfil, _ = Perfil.objects.get_or_create(user=user, defaults={'tipo': 'leitor'})

    if perfil.tipo == 'bibliotecario':
        livros = Livro.objects.all()
        emprestimos = Emprestimo.objects.filter(devolvido=False)
        atrasados = [e for e in emprestimos if e.em_atraso]
        context = {
            'perfil': 'bibliotecario',
            'livros': livros,
            'emprestimos': emprestimos,
            'atrasados': atrasados,
        }
    else:
        meus_emprestimos = Emprestimo.objects.filter(usuario=user)
        livros_disponiveis = Livro.objects.filter(quantidade_exemplares__gt=0)
        context = {
            'perfil': 'leitor',
            'meus_emprestimos': meus_emprestimos,
            'livros_disponiveis': livros_disponiveis,
        }
    return render(request, 'core/dashboard.html', context)

@login_required
def adicionar_livro(request):
    if request.user.perfil.tipo != 'bibliotecario':
        return redirect('dashboard')
    if request.method == 'POST':
        form = LivroForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = LivroForm()
    return render(request, 'core/livro_form.html', {'form': form, 'acao': 'Adicionar'})

@login_required
def editar_livro(request, pk):
    if request.user.perfil.tipo != 'bibliotecario':
        return redirect('dashboard')
    livro = get_object_or_404(Livro, pk=pk)
    if request.method == 'POST':
        form = LivroForm(request.POST, instance=livro)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = LivroForm(instance=livro)
    return render(request, 'core/livro_form.html', {'form': form, 'acao': 'Editar'})

@login_required
def remover_livro(request, pk):
    if request.user.perfil.tipo != 'bibliotecario':
        return redirect('dashboard')
    livro = get_object_or_404(Livro, pk=pk)
    livro.delete()
    return redirect('dashboard')

@login_required
def registrar_emprestimo(request):
    if request.user.perfil.tipo != 'bibliotecario':
        return redirect('dashboard')
    if request.method == 'POST':
        form = EmprestimoForm(request.POST)
        if form.is_valid():
            emp = form.save(commit=False)
            livro = emp.livro
            if livro.quantidade_exemplares > 0:
                livro.quantidade_exemplares -= 1
                livro.save()
                emp.save()
                return redirect('dashboard')
    else:
        form = EmprestimoForm()
    return render(request, 'core/emprestimo_form.html', {'form': form})

@login_required
def registrar_devolucao(request, pk):
    if request.user.perfil.tipo != 'bibliotecario':
        return redirect('dashboard')
    emp = get_object_or_404(Emprestimo, pk=pk)
    if not emp.devolvido:
        emp.devolvido = True
        emp.data_devolucao = timezone.now().date()
        emp.save()
        livro = emp.livro
        livro.quantidade_exemplares += 1
        livro.save()
    return redirect('dashboard')
