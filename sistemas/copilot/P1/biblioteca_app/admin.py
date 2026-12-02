from django.contrib import admin

from .models import Book, Loan, UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role")
    search_fields = ("user__username", "role")


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "publication_year", "isbn", "quantity")
    search_fields = ("title", "author", "isbn")


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "book",
        "loan_date",
        "due_date",
        "return_date",
    )
    list_filter = ("return_date", "loan_date")
    search_fields = ("user__username", "book__title")
