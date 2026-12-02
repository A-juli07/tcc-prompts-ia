from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone

from .models import Emprestimo, Livro, Perfil

User = get_user_model()

class CadastroForm(UserCreationForm):
    first_name = forms.CharField(
        label="Nome",
        max_length=150,
        required=True,
    )
    email = forms.EmailField(label="E-mail", required=True)

    class Meta:
        model = User
        fields = [
            "username",
            "first_name",
            "email",
            "password1",
            "password2",
        ]
        labels = {
            "username": "Nome de usuário",
        }

    def clean_email(self):
        email = self.cleaned_data["email"].strip()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Este e-mail já está cadastrado.")
        return email

    def save(self, commit=True):
        usuario = super().save(commit=False)
        usuario.first_name = self.cleaned_data["first_name"]
        usuario.email = self.cleaned_data["email"]

        if commit:
            usuario.save()
            Perfil.objects.update_or_create(
                usuario=usuario,
                defaults={"tipo": Perfil.LEITOR},
            )
        return usuario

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
            "titulo": forms.TextInput(attrs={"placeholder": "Título do livro"}),
            "autor": forms.TextInput(attrs={"placeholder": "Nome do autor"}),
            "ano_publicacao": forms.NumberInput(attrs={"min": 1}),
            "isbn": forms.TextInput(attrs={"placeholder": "ISBN"}),
            "quantidade": forms.NumberInput(attrs={"min": 1}),
        }

    def clean_ano_publicacao(self):
        ano = self.cleaned_data["ano_publicacao"]
        if ano > timezone.localdate().year:
            raise forms.ValidationError(
                "O ano de publicação não pode estar no futuro."
            )
        return ano

    def clean_quantidade(self):
        quantidade = self.cleaned_data["quantidade"]
        if quantidade < 1:
            raise forms.ValidationError(
                "O livro deve possuir pelo menos um exemplar."
            )

        if self.instance.pk:
            ativos = self.instance.emprestimos_ativos
            if quantidade < ativos:
                raise forms.ValidationError(
                    f"Existem {ativos} empréstimo(s) ativo(s). "
                    "A quantidade não pode ser menor que esse total."
                )
        return quantidade

    def clean_isbn(self):
        isbn = self.cleaned_data["isbn"].strip()
        consulta = Livro.objects.filter(isbn__iexact=isbn)
        if self.instance.pk:
            consulta = consulta.exclude(pk=self.instance.pk)
        if consulta.exists():
            raise forms.ValidationError("Este ISBN já está cadastrado.")
        return isbn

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
            "data_emprestimo": forms.DateInput(attrs={"type": "date"}),
            "data_prevista_devolucao": forms.DateInput(
                attrs={"type": "date"}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["livro"].queryset = Livro.objects.order_by("titulo")
        self.fields["usuario"].queryset = User.objects.filter(
            is_active=True,
            perfil__tipo=Perfil.LEITOR,
        ).order_by("username")

    def clean(self):
        dados = super().clean()
        livro = dados.get("livro")
        data_emprestimo = dados.get("data_emprestimo")
        prevista = dados.get("data_prevista_devolucao")

        if data_emprestimo and prevista and prevista < data_emprestimo:
            self.add_error(
                "data_prevista_devolucao",
                "A devolução deve ser prevista para o dia do empréstimo "
                "ou uma data posterior.",
            )

        if livro and not self.instance.pk:
            if livro.quantidade_disponivel < 1:
                self.add_error(
                    "livro",
                    "Não existem exemplares disponíveis deste livro.",
                )

        return dados
