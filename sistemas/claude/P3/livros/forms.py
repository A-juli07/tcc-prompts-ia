import re
from datetime import timedelta

from django import forms
from django.utils import timezone

from accounts.models import Usuario

from .models import Emprestimo, Livro

PRAZO_PADRAO_DIAS = 14


class LivroForm(forms.ModelForm):
    class Meta:
        model = Livro
        fields = ["titulo", "autor", "ano_publicacao", "isbn", "quantidade"]
        help_texts = {
            "isbn": "10 ou 13 dígitos; hífens e espaços são ignorados.",
        }

    def clean_ano_publicacao(self):
        ano = self.cleaned_data["ano_publicacao"]
        ano_atual = timezone.localdate().year
        if ano < 1000 or ano > ano_atual:
            raise forms.ValidationError(f"Informe um ano entre 1000 e {ano_atual}.")
        return ano

    def clean_isbn(self):
        isbn = re.sub(r"[\s-]", "", self.cleaned_data["isbn"]).upper()
        if not re.fullmatch(r"\d{13}|\d{9}[\dX]", isbn):
            raise forms.ValidationError(
                "ISBN inválido. Use 10 dígitos (o último pode ser X) ou 13 dígitos."
            )
        return isbn

    def clean_quantidade(self):
        quantidade = self.cleaned_data["quantidade"]
        if self.instance.pk:
            ativos = self.instance.emprestimos_ativos()
            if quantidade < ativos:
                raise forms.ValidationError(
                    f"Há {ativos} exemplar(es) emprestado(s) no momento; "
                    "a quantidade não pode ser menor que isso."
                )
        return quantidade


class EmprestimoForm(forms.ModelForm):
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

        self.fields["livro"].queryset = (
            Livro.objects.com_disponibilidade().filter(qtd_disponivel__gt=0)
        )
        self.fields["livro"].label_from_instance = lambda l: (
            f"{l.titulo} — {l.autor} ({l.qtd_disponivel} disponível(is))"
        )

        self.fields["usuario"].label = "Leitor"
        self.fields["usuario"].queryset = Usuario.objects.filter(
            perfil=Usuario.Perfil.LEITOR, is_active=True
        ).order_by("first_name", "username")
        self.fields["usuario"].label_from_instance = lambda u: (
            f"{u.get_full_name() or u.username} ({u.username})"
        )

        if not self.is_bound:
            hoje = timezone.localdate()
            self.fields["data_emprestimo"].initial = hoje
            self.fields["data_prevista_devolucao"].initial = hoje + timedelta(
                days=PRAZO_PADRAO_DIAS
            )

    def clean(self):
        cleaned = super().clean()
        inicio = cleaned.get("data_emprestimo")
        previsto = cleaned.get("data_prevista_devolucao")
        livro = cleaned.get("livro")
        usuario = cleaned.get("usuario")

        if inicio and previsto and previsto < inicio:
            self.add_error(
                "data_prevista_devolucao",
                "A data prevista de devolução não pode ser anterior à data do empréstimo.",
            )

        if livro and usuario:
            ja_tem = Emprestimo.objects.filter(
                livro=livro, usuario=usuario, data_devolucao__isnull=True
            ).exists()
            if ja_tem:
                raise forms.ValidationError(
                    "Este leitor já está com um exemplar deste livro e ainda não o devolveu."
                )
        return cleaned
