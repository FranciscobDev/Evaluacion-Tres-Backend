"""
Rutas maestras de CheckDent.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from apps.citas import views as citas_views

urlpatterns = [
    # Endpoints JWT (Evaluación 4)
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api-auth/', include('rest_framework.urls')),

    # Endpoints API RESTful de Pacientes (Evaluación 4)
    path('api/pacientes/', citas_views.lista_pacientes_api, name='api_pacientes'),
    path('api/pacientes/<int:pk>/', citas_views.detalle_paciente_api, name='api_paciente_detalle'),

    path('admin/', admin.site.urls),
    path('', include('apps.core.urls', namespace='core')),
    path('usuarios/', include('apps.usuarios.urls', namespace='usuarios')),
    path('odontologos/', include('apps.disponibilidad.urls', namespace='disponibilidad')),
    path('recepcion/', include('apps.citas.urls', namespace='citas')),
]

# Servir archivos estáticos y multimedia en desarrollo
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
