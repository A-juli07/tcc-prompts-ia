from django.contrib import admin

from .models import Emprestimo, Livro, Perfil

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
    )
    search_fields = ("titulo", "autor", "isbn")
    list_filter = ("ano_publicacao",)

@admin.register(Emprestimo)
class EmprestimoAdmin(admin.ModelAdmin):
    list_display = (
        "livro",
        "usuario",
        "data_emprestimo",
        "data_prevista_devolucao",
        "data_devolucao_real",
        "mostrar_atraso",
    )
    list_filter = ("data_emprestimo", "data_prevista_devolucao")
    search_fields = ("livro__titulo", "usuario__username")
    readonly_fields = ("criado_em",)

    @admin.display(boolean=True, description="Em atraso")
    def mostrar_atraso(self, obj):
        return obj.atrasado
