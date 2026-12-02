from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError

from .models import Emprestimo, Livro, Profile

User = get_user_model()


class UserSignupForm(UserCreationForm):
    email = forms.EmailField(required=True, label="E-mail")

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
            perfil = user.profile
            perfil.role = Profile.Role.LEITOR
            perfil.save()
        return user


class LivroForm(forms.ModelForm):
    class Meta:
        model = Livro
        fields = [
            "titulo",
            "autor",
            "ano_publicacao",
            "isbn",
            "quantidade_exemplares",
        ]
        labels = {
            "titulo": "Título",
            "autor": "Autor",
            "ano_publicacao": "Ano de publicação",
            "isbn": "ISBN",
            "quantidade_exemplares": "Quantidade de exemplares",
        }

    def clean_quantidade_exemplares(self):
        quantidade = self.cleaned_data.get("quantidade_exemplares")
        if quantidade is not None and quantidade <= 0:
            raise ValidationError("A quantidade de exemplares deve ser maior que zero.")
        return quantidade


class EmprestimoForm(forms.ModelForm):
    class Meta:
        model = Emprestimo
        fields = ["livro", "usuario", "data_prevista_devolucao"]
        labels = {
            "livro": "Livro",
            "usuario": "Usuário",
            "data_prevista_devolucao": "Data prevista de devolução",
        }

    def clean(self):
        cleaned_data = super().clean()
        livro = cleaned_data.get("livro")

        if livro and livro.exemplares_disponiveis <= 0:
            raise ValidationError("Não há exemplares disponíveis para este livro no momento.")

        return cleaned_data
