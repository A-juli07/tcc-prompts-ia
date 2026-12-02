import re
from datetime import timedelta

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone

from .models import Emprestimo, Livro

Usuario = get_user_model()


class CadastroForm(UserCreationForm):
    email = forms.EmailField(label="E-mail", required=True)

    class Meta(UserCreationForm.Meta):
        model = Usuario
        fields = ("username", "email")

    def clean_email(self):
        email = self.cleaned_data["email"].strip()
        if Usuario.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Já existe um usuário com este e-mail.")
        return email


class LivroForm(forms.ModelForm):
    class Meta:
        model = Livro
        fields = ["titulo", "autor", "ano_publicacao", "isbn", "quantidade"]

    def clean_ano_publicacao(self):
        ano = self.cleaned_data["ano_publicacao"]
        if ano < 1:
            raise forms.ValidationError("Informe um ano válido.")
        if ano > timezone.localdate().year:
            raise forms.ValidationError("O ano de publicação não pode estar no futuro.")
        return ano

    def clean_isbn(self):
        isbn = re.sub(r"[\s-]", "", self.cleaned_data["isbn"]).upper()
        if not re.fullmatch(r"(\d{9}[\dX]|\d{13})", isbn):
            raise forms.ValidationError(
                "Informe um ISBN válido com 10 ou 13 caracteres (hífens são opcionais)."
            )
        return isbn

    def clean_quantidade(self):
        quantidade = self.cleaned_data["quantidade"]
        if self.instance.pk:
            emprestados = self.instance.exemplares_emprestados
            if quantidade < emprestados:
                raise forms.ValidationError(
                    f"Há {emprestados} exemplar(es) emprestado(s) no momento; "
                    "a quantidade não pode ser menor que isso."
                )
        return quantidade


class LivroChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return f"{obj.titulo} — {obj.autor} (disponíveis: {obj.copias_disponiveis})"


class UsuarioChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        nome = obj.get_full_name()
        return f"{obj.username} ({nome})" if nome else obj.username


class EmprestimoForm(forms.ModelForm):
    livro = LivroChoiceField(
        queryset=Livro.objects.none(), label="Livro", empty_label="Selecione um livro"
    )
    usuario = UsuarioChoiceField(
        queryset=Usuario.objects.none(),
        label="Usuário",
        empty_label="Selecione um usuário",
    )

    class Meta:
        model = Emprestimo
        fields = ["livro", "usuario", "data_emprestimo", "data_prevista_devolucao"]
        widgets = {
            "data_emprestimo": forms.DateInput(
                attrs={"type": "date"}, format="%Y-%m-%d"
            ),
            "data_prevista_devolucao": forms.DateInput(
                attrs={"type": "date"}, format="%Y-%m-%d"
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["livro"].queryset = Livro.objects.com_disponibilidade().filter(
            copias_disponiveis__gt=0
        )
        self.fields["usuario"].queryset = Usuario.objects.filter(
            is_active=True
        ).order_by("username")
        hoje = timezone.localdate()
        self.fields["data_emprestimo"].initial = hoje
        self.fields["data_prevista_devolucao"].initial = hoje + timedelta(days=14)

    def clean(self):
        dados = super().clean()
        inicio = dados.get("data_emprestimo")
        fim = dados.get("data_prevista_devolucao")
        if inicio and fim and fim < inicio:
            self.add_error(
                "data_prevista_devolucao",
                "A data prevista de devolução não pode ser anterior à data do empréstimo.",
            )
        return dados
