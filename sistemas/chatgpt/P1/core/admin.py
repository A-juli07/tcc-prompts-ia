
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Usuario, Livro, Emprestimo


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("Perfil da biblioteca", {"fields": ("role",)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Perfil da biblioteca", {"fields": ("role",)}),
    )
    list_display = (
        "username",
        "email",
        "first_name",
        "last_name",
        "role",
        "is_active",
    )
    list_filter = ("role", "is_active")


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
        "data_devolucao",
        "exibir_atraso",
    )
    search_fields = ("livro__titulo", "usuario__username")
    list_filter = ("data_emprestimo", "data_devolucao")

    @admin.display(boolean=True, description="Em atraso")
    def exibir_atraso(self, obj):
        return obj.atrasado
