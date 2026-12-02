from django.contrib import admin
from .models import Emprestimo, Livro, Usuario


@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display = ("username", "email", "role", "is_staff", "is_active")
    list_filter = ("role", "is_staff", "is_active")
    search_fields = ("username", "email")


@admin.register(Livro)
class LivroAdmin(admin.ModelAdmin):
    list_display = ("titulo", "autor", "ano_publicacao", "isbn", "quantidade")
    search_fields = ("titulo", "autor", "isbn")


@admin.register(Emprestimo)
class EmprestimoAdmin(admin.ModelAdmin):
    list_display = ("usuario", "livro", "data_emprestimo", "data_prevista_devolucao", "data_devolucao", "atrasado")
    list_filter = ("data_emprestimo", "data_prevista_devolucao", "data_devolucao")
    search_fields = ("usuario__username", "livro__titulo")
