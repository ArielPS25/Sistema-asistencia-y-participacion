from monitoring.models import ModuleOption


def module_options(request):
    """Inyecta las opciones del módulo (con imagenes) en el contexto de las plantillas"""
    try:
        options = {opt.key: opt for opt in ModuleOption.objects.all()}
    except Exception:
        options = {}
    return {'module_options': options}
