from django import forms
from .models import Livro, Emprestimo


class LivroForm(forms.ModelForm):
    class Meta:
        model = Livro
        fields = ["titulo", "autor", "ano_publicacao", "isbn", "quantidade_exemplares"]
        widgets = {
            "titulo": forms.TextInput(attrs={"class": "form-control"}),
            "autor": forms.TextInput(attrs={"class": "form-control"}),
            "ano_publicacao": forms.NumberInput(attrs={"class": "form-control"}),
            "isbn": forms.TextInput(attrs={"class": "form-control"}),
            "quantidade_exemplares": forms.NumberInput(attrs={"class": "form-control"}),
        }


class EmprestimoForm(forms.ModelForm):
    class Meta:
        model = Emprestimo
        fields = ["livro", "usuario", "data_emprestimo", "data_prevista_devolucao"]
        widgets = {
            "livro": forms.Select(attrs={"class": "form-control"}),
            "usuario": forms.Select(attrs={"class": "form-control"}),
            "data_emprestimo": forms.DateInput(
                attrs={"class": "form-control", "type": "date"}
            ),
            "data_prevista_devolucao": forms.DateInput(
                attrs={"class": "form-control", "type": "date"}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Somente livros com exemplares disponíveis aparecem no formulário.
        if not self.instance.pk:
            disponiveis = [l for l in Livro.objects.all() if l.disponivel]
            self.fields["livro"].queryset = Livro.objects.filter(
                pk__in=[l.pk for l in disponiveis]
            )

    def clean(self):
        cleaned = super().clean()
        livro = cleaned.get("livro")
        if livro is not None and not self.instance.pk:
            if not livro.disponivel:
                raise forms.ValidationError(
                    "Não há exemplares disponíveis deste livro no momento."
                )
        return cleaned
