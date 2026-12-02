from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone

from .models import Livro, Emprestimo

User = get_user_model()

class CadastroForm(UserCreationForm):
    email = forms.EmailField(required=True, label="E-mail")

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")
        labels = {"username": "Nome de usuário"}

class LivroForm(forms.ModelForm):
    class Meta:
        model = Livro
        fields = [
            "titulo",
            "autor",
            "ano_publicacao",
            "isbn",
            "quantidade",
        ]
        labels = {
            "titulo": "Título",
            "autor": "Autor",
            "ano_publicacao": "Ano de publicação",
            "isbn": "ISBN",
            "quantidade": "Quantidade de exemplares",
        }
        widgets = {
            "titulo": forms.TextInput(attrs={"class": "campo"}),
            "autor": forms.TextInput(attrs={"class": "campo"}),
            "ano_publicacao": forms.NumberInput(
                attrs={"class": "campo"}
            ),
            "isbn": forms.TextInput(attrs={"class": "campo"}),
            "quantidade": forms.NumberInput(
                attrs={"class": "campo", "min": 0}
            ),
        }

    def clean_ano_publicacao(self):
        ano = self.cleaned_data["ano_publicacao"]
        if ano < 1 or ano > timezone.localdate().year:
            raise forms.ValidationError("Informe um ano válido.")
        return ano

    def clean_quantidade(self):
        quantidade = self.cleaned_data["quantidade"]
        if self.instance.pk:
            if quantidade < self.instance.emprestados:
                raise forms.ValidationError(
                    "A quantidade não pode ser menor que "
                    "o número de exemplares emprestados."
                )
        return quantidade

class EmprestimoForm(forms.ModelForm):
    class Meta:
        model = Emprestimo
        fields = [
            "livro",
            "usuario",
            "data_emprestimo",
            "data_prevista_devolucao",
        ]
        labels = {
            "livro": "Livro",
            "usuario": "Leitor",
            "data_emprestimo": "Data do empréstimo",
            "data_prevista_devolucao": "Data prevista de devolução",
        }
        widgets = {
            "data_emprestimo": forms.DateInput(
                attrs={"type": "date", "class": "campo"}
            ),
            "data_prevista_devolucao": forms.DateInput(
                attrs={"type": "date", "class": "campo"}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["livro"].queryset = Livro.objects.all()
        self.fields["usuario"].queryset = User.objects.filter(
            is_active=True
        ).order_by("username")

    def clean(self):
        dados = super().clean()
        livro = dados.get("livro")
        inicio = dados.get("data_emprestimo")
        prazo = dados.get("data_prevista_devolucao")

        if inicio and prazo and prazo <= inicio:
            self.add_error(
                "data_prevista_devolucao",
                "A devolução deve ser posterior ao empréstimo.",
            )

        if livro and not self.instance.pk and livro.disponiveis < 1:
            self.add_error("livro", "Não há exemplares disponíveis.")

        return dados
