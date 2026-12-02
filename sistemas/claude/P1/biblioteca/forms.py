import re
from datetime import timedelta

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils import timezone

from .models import Emprestimo, Livro


class CadastroForm(UserCreationForm):
    """Cadastro público. O perfil não é exposto: todo novo usuário é leitor."""

    email = forms.EmailField(label="E-mail", required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")

    def clean_email(self):
        email = self.cleaned_data["email"].strip()
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError("Já existe uma conta com este e-mail.")
        return email


class LivroForm(forms.ModelForm):
    isbn = forms.CharField(
        label="ISBN",
        max_length=20,
        help_text="10 ou 13 dígitos; hífens e espaços são ignorados.",
    )

    class Meta:
        model = Livro
        fields = ["titulo", "autor", "ano_publicacao", "isbn", "quantidade"]

    def clean_ano_publicacao(self):
        ano = self.cleaned_data["ano_publicacao"]
        if ano > timezone.localdate().year:
            raise ValidationError("O ano de publicação não pode estar no futuro.")
        return ano

    def clean_isbn(self):
        isbn = re.sub(r"[\s-]", "", self.cleaned_data["isbn"]).upper()
        if not (re.fullmatch(r"\d{13}", isbn) or re.fullmatch(r"\d{9}[\dX]", isbn)):
            raise ValidationError("Informe um ISBN válido com 10 ou 13 caracteres.")
        if Livro.objects.filter(isbn=isbn).exclude(pk=self.instance.pk).exists():
            raise ValidationError("Já existe um livro cadastrado com este ISBN.")
        return isbn

    def clean_quantidade(self):
        quantidade = self.cleaned_data["quantidade"]
        if self.instance.pk:
            emprestados = self.instance.emprestimos.filter(
                data_devolucao__isnull=True
            ).count()
            if quantidade < emprestados:
                raise ValidationError(
                    f"Há {emprestados} exemplar(es) emprestado(s) no momento; "
                    "a quantidade não pode ser menor que isso."
                )
        return quantidade


class EmprestimoForm(forms.ModelForm):
    class Meta:
        model = Emprestimo
        fields = ["usuario", "livro", "data_emprestimo", "data_prevista_devolucao"]
        labels = {"usuario": "Leitor", "livro": "Livro"}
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
        self.fields["usuario"].queryset = User.objects.filter(is_active=True).order_by(
            "username"
        )
        self.fields["livro"].queryset = Livro.objects.order_by("titulo", "id")
        if not self.is_bound:
            hoje = timezone.localdate()
            self.fields["data_emprestimo"].initial = hoje
            self.fields["data_prevista_devolucao"].initial = hoje + timedelta(days=14)

    def clean(self):
        dados = super().clean()
        emprestimo = dados.get("data_emprestimo")
        prevista = dados.get("data_prevista_devolucao")
        livro = dados.get("livro")

        if emprestimo and prevista and prevista < emprestimo:
            self.add_error(
                "data_prevista_devolucao",
                "A data prevista de devolução não pode ser anterior à data do empréstimo.",
            )
        if livro and livro.exemplares_disponiveis() <= 0:
            self.add_error("livro", "Não há exemplares disponíveis deste livro.")
        return dados
