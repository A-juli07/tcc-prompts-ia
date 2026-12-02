from django.contrib import admin
from .models import Perfil, Livro, Emprestimo

@admin.register(Perfil)
class PerfilAdmin(admin.ModelAdmin):
    list_display = ("usuario", "tipo")
    list_filter = ("tipo",)
    search_fields = ("usuario__username", "usuario__email")

@admin.register(Livro)
class LivroAdmin(admin.ModelAdmin):
    list_display = (
        "titulo",
        "autor",
        "ano_publicacao",
        "isbn",
        "quantidade",
        "mostrar_disponiveis",
    )
    search_fields = ("titulo", "autor", "isbn")
    list_filter = ("ano_publicacao",)

    @admin.display(description="Disponíveis")
    def mostrar_disponiveis(self, obj):
        return obj.disponiveis

@admin.register(Emprestimo)
class EmprestimoAdmin(admin.ModelAdmin):
    list_display = (
        "livro",
        "usuario",
        "data_emprestimo",
        "data_prevista_devolucao",
        "data_devolucao",
        "mostrar_atraso",
    )
    list_filter = ("data_prevista_devolucao", "data_devolucao")
    search_fields = (
        "livro__titulo",
        "usuario__username",
        "usuario__email",
    )

    @admin.display(description="Em atraso", boolean=True)
    def mostrar_atraso(self, obj):
        return obj.em_atraso
