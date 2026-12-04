from unittest import mock

from django.contrib.auth.models import User, Group, Permission
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.test import APITestCase

from .models import EspecialidadOdontologica, TratamientoOdontologico
from .permissions import PermisoTratamientos
from . import views

# Create your tests here.


class TratamientosAPITests(APITestCase):
    """Pruebas de la API REST de tratamientos (Evaluación 4)."""

    def setUp(self):
        self.especialidad = EspecialidadOdontologica.objects.create(
            codigo_area='ESP-TST',
            nombre='Especialidad de Prueba',
            descripcion='Solo para tests',
        )
        self.tratamiento = TratamientoOdontologico.objects.create(
            especialidad=self.especialidad,
            codigo='TRT-TST-001',
            nombre='Tratamiento de Prueba',
            descripcion='Descripción de prueba',
            arancel=50000,
        )
        self.url_lista = reverse('core:api_tratamientos')
        self.url_detalle = reverse('core:api_tratamiento_detalle', args=[self.tratamiento.pk])
        self.datos = {
            'especialidad': self.especialidad.pk,
            'codigo': 'TRT-TST-002',
            'nombre': 'Nuevo Tratamiento',
            'descripcion': 'Creado desde la API',
            'arancel': 30000,
            'duracion_minutos': 30,
            'cupos_diarios': 3,
            'estado': 'disponible',
        }

    def test_get_lista_200(self):
        respuesta = self.client.get(self.url_lista)
        self.assertEqual(respuesta.status_code, status.HTTP_200_OK)
        self.assertEqual(len(respuesta.data), 1)
        self.assertEqual(respuesta.data[0]['codigo'], 'TRT-TST-001')

    def test_post_crea_201(self):
        respuesta = self.client.post(self.url_lista, self.datos, format='json')
        self.assertEqual(respuesta.status_code, status.HTTP_201_CREATED)
        self.assertTrue(TratamientoOdontologico.objects.filter(codigo='TRT-TST-002').exists())

    def test_put_actualiza_200(self):
        datos = {**self.datos, 'codigo': 'TRT-TST-001', 'nombre': 'Editado con PUT'}
        respuesta = self.client.put(self.url_detalle, datos, format='json')
        self.assertEqual(respuesta.status_code, status.HTTP_200_OK)
        self.tratamiento.refresh_from_db()
        self.assertEqual(self.tratamiento.nombre, 'Editado con PUT')

    def test_patch_actualiza_200(self):
        respuesta = self.client.patch(self.url_detalle, {'arancel': 99000}, format='json')
        self.assertEqual(respuesta.status_code, status.HTTP_200_OK)
        self.tratamiento.refresh_from_db()
        self.assertEqual(self.tratamiento.arancel, 99000)

    def test_delete_elimina_204(self):
        respuesta = self.client.delete(self.url_detalle)
        self.assertEqual(respuesta.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(TratamientoOdontologico.objects.filter(pk=self.tratamiento.pk).exists())

    def test_arancel_negativo_400(self):
        datos = {**self.datos, 'arancel': -100}
        respuesta = self.client.post(self.url_lista, datos, format='json')
        self.assertEqual(respuesta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('arancel', respuesta.data)


class TokenJWTTests(APITestCase):
    """El endpoint /api/token/ entrega los dos tokens JWT."""

    def test_token_entrega_access_y_refresh(self):
        User.objects.create_user(username='prueba', password='clave12345')
        respuesta = self.client.post(
            reverse('token_obtain_pair'),
            {'username': 'prueba', 'password': 'clave12345'},
            format='json',
        )
        self.assertEqual(respuesta.status_code, status.HTTP_200_OK)
        self.assertIn('access', respuesta.data)
        self.assertIn('refresh', respuesta.data)

    def test_token_con_clave_incorrecta_401(self):
        User.objects.create_user(username='prueba', password='clave12345')
        respuesta = self.client.post(
            reverse('token_obtain_pair'),
            {'username': 'prueba', 'password': 'incorrecta'},
            format='json',
        )
        self.assertEqual(respuesta.status_code, status.HTTP_401_UNAUTHORIZED)


# Permisos de la "Opción 2", aplicados solo durante el test (las vistas reales siguen comentadas)
PERMISOS_OPCION_2 = [IsAuthenticated, PermisoTratamientos]


@mock.patch.object(views.lista_tratamientos_api.cls, 'permission_classes', PERMISOS_OPCION_2)
@mock.patch.object(views.detalle_tratamiento_api.cls, 'permission_classes', PERMISOS_OPCION_2)
class PermisosGrupoAPITests(APITestCase):
    """Con IsAuthenticated + PermisoTratamientos, el grupo limitado solo puede leer."""

    def setUp(self):
        especialidad = EspecialidadOdontologica.objects.create(
            codigo_area='ESP-TST', nombre='Especialidad de Prueba', descripcion='x',
        )
        self.tratamiento = TratamientoOdontologico.objects.create(
            especialidad=especialidad, codigo='TRT-TST-001',
            nombre='Tratamiento de Prueba', descripcion='x', arancel=50000,
        )
        self.url_lista = reverse('core:api_tratamientos')
        self.url_detalle = reverse('core:api_tratamiento_detalle', args=[self.tratamiento.pk])

        # Mismo grupo que crea poblar_datos: solo permisos "view"
        grupo = Group.objects.create(name='Consulta API Limitada')
        grupo.permissions.set(Permission.objects.filter(
            codename__in=['view_tratamientoodontologico', 'view_paciente']
        ))
        self.operador = User.objects.create_user(username='operador.api', password='operador123')
        self.operador.groups.add(grupo)
        self.admin = User.objects.create_superuser(username='admin', password='admin123')

    def autenticar_con_token(self, usuario, clave):
        respuesta = self.client.post(
            reverse('token_obtain_pair'), {'username': usuario, 'password': clave}, format='json'
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {respuesta.data['access']}")

    def test_sin_token_401(self):
        respuesta = self.client.get(self.url_lista)
        self.assertEqual(respuesta.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_operador_puede_leer_200(self):
        self.autenticar_con_token('operador.api', 'operador123')
        respuesta = self.client.get(self.url_lista)
        self.assertEqual(respuesta.status_code, status.HTTP_200_OK)

    def test_operador_no_puede_eliminar_403(self):
        self.autenticar_con_token('operador.api', 'operador123')
        respuesta = self.client.delete(self.url_detalle)
        self.assertEqual(respuesta.status_code, status.HTTP_403_FORBIDDEN)
        self.assertTrue(TratamientoOdontologico.objects.filter(pk=self.tratamiento.pk).exists())

    def test_operador_no_puede_crear_ni_editar_403(self):
        self.autenticar_con_token('operador.api', 'operador123')
        self.assertEqual(self.client.post(self.url_lista, {}, format='json').status_code, 403)
        self.assertEqual(self.client.patch(self.url_detalle, {'arancel': 1}, format='json').status_code, 403)

    def test_admin_puede_eliminar_204(self):
        self.autenticar_con_token('admin', 'admin123')
        respuesta = self.client.delete(self.url_detalle)
        self.assertEqual(respuesta.status_code, status.HTTP_204_NO_CONTENT)
