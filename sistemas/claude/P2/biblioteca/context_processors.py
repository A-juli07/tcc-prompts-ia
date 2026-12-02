from .permissions import eh_bibliotecario


def perfil_usuario(request):
    """Disponibiliza 'eh_bibliotecario' em todos os templates."""
    return {"eh_bibliotecario": eh_bibliotecario(request.user)}
