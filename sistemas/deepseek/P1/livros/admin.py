from django.contrib import admin
from .models import Livro, Emprestimo


@admin.register(Livro)
class LivroAdmin(admin.ModelAdmin):
    list_display = ("titulo", "autor", "ano_publicacao", "isbn", "quantidade_exemplares")
    search_fields = ("titulo", "autor", "isbn")


@admin.register(Emprestimo)
class EmprestimoAdmin(admin.ModelAdmin):
    list_display = (
        "livro",
        "usuario",
        "data_emprestimo",
        "data_prevista_devolucao",
        "data_devolucao",
        "devolvido",
    )
    list_filter = ("devolvido",)
    search_fields = ("livro__titulo", "usuario__username")
