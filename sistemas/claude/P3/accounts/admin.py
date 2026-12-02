from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Usuario


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    list_display = ("username", "email", "first_name", "last_name", "perfil", "is_staff")
    list_filter = ("perfil", "is_staff", "is_active")
    fieldsets = UserAdmin.fieldsets + (("Perfil na biblioteca", {"fields": ("perfil",)}),)
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Dados adicionais", {"fields": ("email", "perfil")}),
    )
