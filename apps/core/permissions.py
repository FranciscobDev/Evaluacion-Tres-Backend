"""
Permisos propios para la API REST de CheckDent (Evaluación 4).

DRF trae DjangoModelPermissions, pero necesita un queryset en la vista y
nuestras vistas son funciones con @api_view. Por eso esta clase traduce el
método HTTP al permiso de Django correspondiente al modelo indicado:

    GET / HEAD / OPTIONS -> view_<modelo>
    POST                 -> add_<modelo>
    PUT / PATCH          -> change_<modelo>
    DELETE               -> delete_<modelo>
"""

from rest_framework.permissions import BasePermission

from apps.core.models import TratamientoOdontologico
from apps.citas.models import Paciente


class PermisosPorModelo(BasePermission):
    """Clase base: cada subclase indica en 'modelo' qué modelo protege."""

    modelo = None

    acciones_por_metodo = {
        'GET': 'view',
        'HEAD': 'view',
        'OPTIONS': 'view',
        'POST': 'add',
        'PUT': 'change',
        'PATCH': 'change',
        'DELETE': 'delete',
    }

    message = 'Tu grupo no tiene permiso para realizar esta acción.'

    def has_permission(self, request, view):
        usuario = request.user

        # Sin token/sesión -> False; DRF lo transforma en 401 (no autenticado)
        if not usuario or not usuario.is_authenticated:
            return False

        # El superusuario siempre pasa
        if usuario.is_superuser:
            return True

        accion = self.acciones_por_metodo.get(request.method)
        if accion is None:
            return False

        meta = self.modelo._meta
        # Ej: 'core.delete_tratamientoodontologico'
        return usuario.has_perm(f'{meta.app_label}.{accion}_{meta.model_name}')


class PermisoTratamientos(PermisosPorModelo):
    modelo = TratamientoOdontologico


class PermisoPacientes(PermisosPorModelo):
    modelo = Paciente
