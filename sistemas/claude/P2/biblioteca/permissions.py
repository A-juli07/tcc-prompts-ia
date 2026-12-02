from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied

from .models import Perfil


def eh_bibliotecario(user):
    if not user.is_authenticated:
        return False
    perfil = getattr(user, "perfil", None)
    return perfil is not None and perfil.tipo == Perfil.BIBLIOTECARIO


def bibliotecario_requerido(view):
    """Exige login e perfil de bibliotecário; caso contrário, nega o acesso."""

    @wraps(view)
    def _envolvida(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        if not eh_bibliotecario(request.user):
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return _envolvida
