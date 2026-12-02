from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def usuario_eh_bibliotecario(user):
    if not user.is_authenticated:
        return False
    perfil = getattr(user, "perfil", None)
    return perfil is not None and perfil.eh_bibliotecario


def bibliotecario_required(view):
    """Exige login e perfil de bibliotecário (caso contrário, responde 403)."""

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not usuario_eh_bibliotecario(request.user):
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return login_required(wrapper)
