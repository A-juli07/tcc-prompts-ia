
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone

from .models import Usuario, Livro, Emprestimo


class CadastroUsuarioForm(UserCreationForm):
    email = forms.EmailField(required=True, label="E-mail")

    class Meta:
        model = Usuario
        fields = [
            "username",
            "first_name",
            "last_name",
            "email",
        ]
        labels = {
            "username": "Nome de usuário",
            "first_name": "Nome",
            "last_name": "Sobrenome",
        }

    def save(self, commit=True):
        usuario = super().save(commit=False)
        usuario.email = self.cleaned_data["email"]
        usuario.role = Usuario.Perfil.LEITOR

        if commit:
            usuario.save()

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
        widgets = {
            "titulo": forms.TextInput(attrs={"placeholder": "Título"}),
            "autor": forms.TextInput(attrs={"placeholder": "Autor"}),
            "ano_publicacao": forms.NumberInput(attrs={"min": 1}),
            "isbn": forms.TextInput(attrs={"placeholder": "ISBN"}),
            "quantidade": forms.NumberInput(attrs={"min": 0}),
        }

    def clean_ano_publicacao(self):
        ano = self.cleaned_data["ano_publicacao"]

        if ano < 1 or ano > timezone.localdate().year:
            raise forms.ValidationError(
                "Informe um ano de publicação válido."
            )

        return ano

    def clean_quantidade(self):
        quantidade = self.cleaned_data["quantidade"]

        if self.instance.pk:
            emprestados = self.instance.quantidade_emprestada

            if quantidade < emprestados:
                raise forms.ValidationError(
                    "A quantidade não pode ser inferior aos "
                    "exemplares atualmente emprestados."
                )

        return quantidade


class EmprestimoForm(forms.ModelForm):
    class Meta:
        model = Emprestimo
        fields = ["livro", "usuario", "data_prevista_devolucao"]
        widgets = {
            "data_prevista_devolucao": forms.DateInput(
                attrs={"type": "date"},
                format="%Y-%m-%d",
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["livro"].queryset = Livro.objects.order_by("titulo")
        self.fields["usuario"].queryset = Usuario.objects.filter(
            role=Usuario.Perfil.LEITOR,
            is_active=True,
        ).order_by("username")

    def clean_data_prevista_devolucao(self):
        data = self.cleaned_data["data_prevista_devolucao"]

        if data < timezone.localdate():
            raise forms.ValidationError(
                "A data prevista não pode estar no passado."
            )

        return data

    def clean(self):
        dados = super().clean()
        livro = dados.get("livro")

        if livro and not self.instance.pk:
            if livro.disponiveis < 1:
                raise forms.ValidationError(
                    "Não há exemplares disponíveis deste livro."
                )

        return dados
