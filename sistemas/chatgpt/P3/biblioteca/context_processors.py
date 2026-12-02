from .models import Perfil

def perfil_usuario(request):
    if not request.user.is_authenticated:
        return {"perfil_atual": None}

    perfil, _ = Perfil.objects.get_or_create(
        usuario=request.user,
        defaults={"tipo": Perfil.LEITOR},
    )
    return {"perfil_atual": perfil}
