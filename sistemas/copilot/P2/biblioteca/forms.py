from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from .models import Emprestimo, Livro

Usuario = get_user_model()


class UsuarioRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = Usuario
        fields = ("username", "email", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.role = "LEITOR"
        if commit:
            user.save()
        return user


class LivroForm(forms.ModelForm):
    class Meta:
        model = Livro
        fields = ["titulo", "autor", "ano_publicacao", "isbn", "quantidade"]
        labels = {
            "titulo": "Título",
            "autor": "Autor",
            "ano_publicacao": "Ano de publicação",
            "isbn": "ISBN",
            "quantidade": "Quantidade de exemplares",
        }


class EmprestimoForm(forms.ModelForm):
    class Meta:
        model = Emprestimo
        fields = ["usuario", "livro", "data_prevista_devolucao"]
        labels = {
            "usuario": "Usuário",
            "livro": "Livro",
            "data_prevista_devolucao": "Data prevista de devolução",
        }
        widgets = {
            "data_prevista_devolucao": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["usuario"].queryset = Usuario.objects.order_by("username")
        self.fields["livro"].queryset = Livro.objects.order_by("titulo")


class PasswordResetRequestForm(forms.Form):
    email = forms.EmailField(label="E-mail")


class SetPasswordForm(forms.Form):
    password1 = forms.CharField(label="Nova senha", widget=forms.PasswordInput)
    password2 = forms.CharField(label="Confirme a nova senha", widget=forms.PasswordInput)

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get("password1")
        password2 = cleaned_data.get("password2")

        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("As senhas não conferem.")

        return cleaned_data

    def save(self):
        if self.user is not None:
            self.user.set_password(self.cleaned_data["password1"])
            self.user.save()
