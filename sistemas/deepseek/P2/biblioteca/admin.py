from django.contrib import admin

from .models import Livro, Emprestimo, Perfil


@admin.register(Perfil)
class PerfilAdmin(admin.ModelAdmin):
    list_display = ("usuario", "tipo")
    list_filter = ("tipo",)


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
        "em_atraso",
    )
    list_filter = ("data_devolucao",)
