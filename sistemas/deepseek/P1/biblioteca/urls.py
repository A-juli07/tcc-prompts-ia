from django.contrib import admin
from django.urls import path, include
from livros import views as livros_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", livros_views.home, name="home"),
    path("contas/", include("contas.urls")),
    path("livros/", include("livros.urls")),
]
