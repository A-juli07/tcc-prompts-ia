from datetime import date

from django.conf import settings
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver


class UserProfile(models.Model):
    ROLE_CHOICES = [
        ("bibliotecario", "Bibliotecário"),
        ("leitor", "Leitor"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default="leitor",
    )

    def __str__(self):
        return f"{self.user.username} ({self.role})"


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    profile, _ = UserProfile.objects.get_or_create(user=instance)
    if not profile.role:
        profile.role = "leitor"
        profile.save()


class Book(models.Model):
    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255)
    publication_year = models.PositiveIntegerField()
    isbn = models.CharField(max_length=20, unique=True)
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["title", "author"]

    def __str__(self):
        return f"{self.title} - {self.author}"

    @property
    def available_copies(self):
        active_loans = self.loan_set.filter(return_date__isnull=True).count()
        return max(self.quantity - active_loans, 0)


class Loan(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    loan_date = models.DateField()
    due_date = models.DateField()
    return_date = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["-loan_date"]

    def __str__(self):
        return f"{self.user.username} - {self.book.title}"

    @property
    def is_overdue(self):
        if self.return_date is not None:
            return False
        return self.due_date < date.today()

    @property
    def status(self):
        if self.return_date is not None:
            return "Devolvido"
        if self.is_overdue:
            return "Em atraso"
        return "Empréstimo ativo"
