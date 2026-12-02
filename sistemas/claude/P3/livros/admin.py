from django.contrib import admin

from .models import Emprestimo, Livro


@admin.register(Livro)
class LivroAdmin(admin.ModelAdmin):
    list_display = ("titulo", "autor", "ano_publicacao", "isbn", "quantidade")
    search_fields = ("titulo", "autor", "isbn")


@admin.register(Emprestimo)
class EmprestimoAdmin(admin.ModelAdmin):
    list_display = (
        "livro",
        "usuario",
        "data_emprestimo",
        "data_prevista_devolucao",
        "data_devolucao",
    )
    list_filter = ("data_devolucao",)
    search_fields = ("livro__titulo", "usuario__username")
