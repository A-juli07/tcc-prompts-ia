from django import forms
from django.core.exceptions import ValidationError

from .models import Book, Loan


class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ["title", "author", "publication_year", "isbn", "quantity"]

    def clean_quantity(self):
        quantity = self.cleaned_data.get("quantity")
        if quantity is None or quantity <= 0:
            raise ValidationError("A quantidade de exemplares deve ser maior que zero.")
        return quantity

    def clean_isbn(self):
        isbn = self.cleaned_data.get("isbn")
        if isbn:
            isbn = isbn.strip()
        return isbn


class LoanForm(forms.ModelForm):
    class Meta:
        model = Loan
        fields = ["user", "book", "loan_date", "due_date"]

    def clean(self):
        cleaned_data = super().clean()
        book = cleaned_data.get("book")
        loan_date = cleaned_data.get("loan_date")
        due_date = cleaned_data.get("due_date")

        if book and loan_date and due_date and due_date < loan_date:
            raise ValidationError(
                "A data prevista de devolução deve ser igual ou posterior à data do empréstimo."
            )

        if book and book.available_copies <= 0:
            raise ValidationError("Não há exemplares disponíveis para este livro.")

        return cleaned_data
