from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Livro, Emprestimo


class CadastroUsuarioForm(UserCreationForm):
    email = forms.EmailField(required=False, label="E-mail")

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")


class LivroForm(forms.ModelForm):
    class Meta:
        model = Livro
        fields = ["titulo", "autor", "ano_publicacao", "isbn", "quantidade_exemplares"]
        widgets = {
            "ano_publicacao": forms.NumberInput(attrs={"min": 1, "max": 2100}),
            "quantidade_exemplares": forms.NumberInput(attrs={"min": 1}),
        }

    def clean_ano_publicacao(self):
        ano = self.cleaned_data["ano_publicacao"]
        if ano < 1 or ano > 2100:
            raise forms.ValidationError("Informe um ano válido.")
        return ano


class EmprestimoForm(forms.ModelForm):
    class Meta:
        model = Emprestimo
        fields = ["livro", "usuario", "data_emprestimo", "data_prevista_devolucao"]
        widgets = {
            "data_emprestimo": forms.DateInput(attrs={"type": "date"}),
            "data_prevista_devolucao": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Só exibe livros com exemplares disponíveis (na criação).
        if not self.instance.pk:
            disponiveis = [livro.pk for livro in Livro.objects.all() if livro.exemplares_disponiveis > 0]
            self.fields["livro"].queryset = Livro.objects.filter(pk__in=disponiveis)
        # Só exibe leitores.
        self.fields["usuario"].queryset = User.objects.filter(perfil__tipo="leitor").order_by("username")

    def clean(self):
        cleaned = super().clean()
        livro = cleaned.get("livro")
        data_emprestimo = cleaned.get("data_emprestimo")
        data_prevista = cleaned.get("data_prevista_devolucao")

        if data_emprestimo and data_prevista and data_prevista < data_emprestimo:
            raise forms.ValidationError(
                "A data prevista de devolução não pode ser anterior à data do empréstimo."
            )

        if livro and not self.instance.pk and livro.exemplares_disponiveis <= 0:
            raise forms.ValidationError("Não há exemplares disponíveis para este livro.")

        return cleaned
