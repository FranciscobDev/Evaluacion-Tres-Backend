# Evaluacion-Tres-Backend
Es la evaluación tres haremos una pagina de gestión de citas para una clinica dental llamada CheckDent con Python/Django

Nombre de la Organización o Plataforma: CheckDent
Modelo de Negocio / Giro: Centro de atención Dental
Integrantes del Equipo: Francisco josue Briones Contreras , Mauricio Agustin Manterola Lopez
Entidad de Contexto / Agrupación (ORM): EspecialidadMedica
Entidad Principal Gestionable (ORM): PrestacionMedica
Propósito de la Sesión (request.session): implementar el Cotizador



Uso de Inteligencia Artificial en el desarrollo

Organización de los datos: Se usó IA para diseñar cómo se guardan de forma segura las especialidades y los tratamientos en la base de datos

Seguridad y permisos: Se le pidió ayuda a la IA para crear los "candados" del sistema, garantizando que un dentista no pueda entrar a las configuraciones del administrador, y que cada trabajador solo vea las pantallas que le corresponden a su cargo.

Sistema de presupuestos: Se diseñó una función para que la clínica pueda armar cotizaciones o presupuestos dentales en tiempo real.

---

# Evaluación 4 – API REST con DRF y JWT

API RESTful para **Tratamientos Odontológicos** y **Pacientes**, construida con Django REST Framework (vistas `@api_view`), autenticación con **JWT** (SimpleJWT), permisos por grupo y un cliente Front End en `/api-cliente/` que la consume con `fetch`.

## Instalación en Windows

Se recomienda usar un entorno virtual (`venv`) para que las librerías del proyecto queden separadas del Python del sistema.

```powershell
# 1. Clonar el repositorio
git clone https://github.com/FranciscobDev/Evaluacion-Tres-Backend.git
cd Evaluacion-Tres-Backend

# 2. Crear el entorno virtual (si "python" abre la Microsoft Store, usar: py -3.14 -m venv venv)
python -m venv venv

# 3. Activarlo (el prompt mostrará "(venv)")
venv\Scripts\Activate.ps1

# 4. Instalar dependencias (siempre con "python -m pip", no "pip" a secas)
python -m pip install -r requirements.txt

# 5. Crear las tablas y cargar datos de prueba
python manage.py migrate
python manage.py poblar_datos

# 6. Levantar el servidor
python manage.py runserver
```

> **Nota:** si PowerShell bloquea `Activate.ps1` con un error de "ejecución de scripts deshabilitada", ejecutar una sola vez:
> ```powershell
> Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
> ```
> Alternativa sin activar: usar directamente `venv\Scripts\python.exe manage.py runserver`.

### Errores comunes

| Error | Causa | Solución |
|---|---|---|
| `ModuleNotFoundError: No module named 'rest_framework_simplejwt'` | Las dependencias nuevas no se instalaron en el Python que ejecuta el proyecto (por ejemplo, se usó el Python global en vez del `venv`). | Activar el venv y ejecutar `python -m pip install -r requirements.txt`. Verificar con `python -m pip show djangorestframework-simplejwt`. |
| `python` abre la Microsoft Store | Alias de Windows. | Usar `py -3.14 -m venv venv` y luego activar el venv. |
| `Activate.ps1 no se puede cargar...` | Política de ejecución de PowerShell. | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`. |
| La API responde `401 token_not_valid` | El token JWT venció (dura 60 minutos). | Pedir un token nuevo en `/api/token/` o renovarlo en `/api/token/refresh/`. |

## Endpoints

| Método | URL | Qué hace |
|---|---|---|
| POST | `/api/token/` | Recibe `username` y `password`; entrega `access` y `refresh` (JWT). |
| POST | `/api/token/refresh/` | Recibe `refresh`; entrega un nuevo `access`. |
| GET | `/api/tratamientos/` | Lista todos los tratamientos. |
| POST | `/api/tratamientos/` | Crea un tratamiento. |
| GET | `/api/tratamientos/<id>/` | Detalle de un tratamiento. |
| PUT | `/api/tratamientos/<id>/` | Actualización completa de un tratamiento. |
| PATCH | `/api/tratamientos/<id>/` | Actualización parcial de un tratamiento. |
| DELETE | `/api/tratamientos/<id>/` | Elimina un tratamiento (409 si tiene registros asociados). |
| GET / POST | `/api/pacientes/` | Lista / crea pacientes. |
| GET / PUT / PATCH / DELETE | `/api/pacientes/<id>/` | Detalle / actualiza / elimina un paciente. |
| GET | `/api-cliente/` | Front End que consume la API con `fetch`. |
| GET | `/api-auth/login/` | Login de la API navegable de DRF (sesión). |

Códigos de respuesta usados: `200` OK, `201` creado, `204` eliminado, `400` datos inválidos (ej. arancel negativo), `401` sin token o token inválido, `403` sin permiso, `404` no existe, `409` conflicto.

## Cómo obtener y usar el token JWT

1. Pedir el token:

```http
POST /api/token/
Content-Type: application/json

{ "username": "admin", "password": "admin123" }
```

Respuesta:

```json
{ "refresh": "eyJhbGciOi...", "access": "eyJhbGciOi..." }
```

2. Enviar el `access` en cada petición, en el header **Authorization**:

```
Authorization: Bearer eyJhbGciOi...
```

En PowerShell:

```powershell
$t = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/token/ -ContentType "application/json" -Body '{"username":"admin","password":"admin123"}'
Invoke-RestMethod -Uri http://127.0.0.1:8000/api/tratamientos/ -Headers @{ Authorization = "Bearer $($t.access)" }
```

El `access` dura **60 minutos** y el `refresh` **1 día** (configurado en `SIMPLE_JWT` de `settings.py`).

## Ejemplos para Postman

En Postman: pestaña **Authorization → Bearer Token** (pegar el `access`) y en **Body → raw → JSON** el contenido.

**POST** `http://127.0.0.1:8000/api/tratamientos/`

```json
{
  "especialidad": 1,
  "codigo": "TRT-LIM-001",
  "nombre": "Limpieza Dental Profunda",
  "descripcion": "Destartraje supragingival y pulido coronario.",
  "arancel": 35000,
  "duracion_minutos": 45,
  "cupos_diarios": 6,
  "estado": "disponible"
}
```

**PUT** `http://127.0.0.1:8000/api/tratamientos/<id>/` (se envían todos los campos obligatorios)

```json
{
  "especialidad": 1,
  "codigo": "TRT-LIM-001",
  "nombre": "Limpieza Dental Profunda con Flúor",
  "descripcion": "Destartraje, pulido coronario y aplicación de flúor.",
  "arancel": 42000,
  "duracion_minutos": 60,
  "cupos_diarios": 5,
  "estado": "disponible"
}
```

**PATCH** `http://127.0.0.1:8000/api/tratamientos/<id>/` (solo el campo a cambiar)

```json
{ "arancel": 45000 }
```

## Credenciales de prueba

Se crean con `python manage.py poblar_datos`.

| Usuario | Contraseña | Rol en la API |
|---|---|---|
| `admin` | `admin123` | Superusuario: puede hacer todo (también entra a `/admin/`). |
| `operador.api` | `operador123` | Grupo **"Consulta API Limitada"**: solo lectura (`view_tratamientoodontologico` y `view_paciente`). |

## Permisos en las vistas API

Cada vista API (`apps/core/views.py` y `apps/citas/views.py`) tiene dos líneas comentadas. Se descomenta **solo una**:

```python
# @permission_classes([IsAuthenticated])  # Descomentar en revisión para exigir JWT (Punto 4.2)
# @permission_classes([IsAuthenticated, PermisoTratamientos])  # Opción 2: token JWT + permisos del grupo (usar solo una de las dos)
```

- **Opción 1:** cualquier usuario con token válido puede hacer todo.
- **Opción 2:** además revisa los permisos del grupo del usuario (`apps/core/permissions.py`): `GET → view`, `POST → add`, `PUT/PATCH → change`, `DELETE → delete`. El superusuario pasa siempre.

## Front End (`/api-cliente/`)

La página tiene **dos candados distintos**:

| Candado | Qué protege | Cómo se pasa | Si falla |
|---|---|---|---|
| Sesión de Django (`@login_required` + `@user_passes_test`) | Abrir la página `/api-cliente/` (solo administradores) | Iniciar sesión en el sitio (`/usuarios/login/`) | Redirige al login |
| JWT + permisos de grupo | Lo que se puede hacer en la API | "Obtener Token" dentro de la página | `401` / `403` |

`apiFetch` usa `credentials: 'omit'`: **no envía la cookie de sesión**, así la API solo reconoce al usuario del JWT. Por eso se puede estar conectado al sitio como admin y probar la API como `operador.api`.

**Funciones:**

1. Abrir `http://127.0.0.1:8000/api-cliente/` (menú **Cliente API**) con sesión de administrador.
2. **Autenticación JWT:** usuario y contraseña → "Obtener Token". Se guardan el `access` y el `refresh` en el navegador (`localStorage`) y el `access` se envía como `Authorization: Bearer ...`.
3. **Credenciales rápidas** (solo con `DEBUG = True`): clic en `admin / admin123` u `operador.api / operador123` para rellenar el formulario.
4. **Renovar Token:** hace `POST /api/token/refresh/` con el `refresh` y actualiza el `access`. Además, si una petición responde `401 token_not_valid` y hay `refresh`, el token se renueva **automáticamente una vez** y la petición se reintenta.
5. **Copiar Bearer Token:** copia `Bearer <access>` al portapapeles para pegarlo en Postman (deshabilitado si no hay token).
6. **Cerrar sesión JWT:** borra el `access` y el `refresh` del navegador.
7. Pestañas **Tratamientos** y **Pacientes**: listar (GET), **Ver** un registro (GET `/<id>/`), crear (POST), editar (PUT) y eliminar (DELETE).
8. **Alertas** arriba de la página según el código HTTP (se cierran solas a los 5 segundos):

| Código | Alerta |
|---|---|
| 200 / 201 / 204 | Verde: acción realizada |
| 400 | "Datos inválidos" + error de cada campo (ej. `arancel: ...`) |
| 401 | "Requiere iniciar sesión con JWT" |
| 403 | "Tu grupo no tiene permiso para esta acción" |
| 404 | "No encontrado" |
| 409 | Mensaje del backend (ej. paciente con citas registradas) |

9. La **consola** de abajo muestra el método, la URL, el código HTTP y el JSON de la última respuesta.

## Guion de demo para clases

1. **Entrar al sitio como admin** (`/usuarios/login/`, `admin / admin123`) y abrir **`/api-cliente/`**.
2. **GET sin token:** pulsar "Cerrar sesión JWT" y luego "Refrescar GET" → alerta verde, `200` (los permisos están comentados).
3. **Descomentar la Opción 1** (`@permission_classes([IsAuthenticated])`) en las 4 vistas API y guardar → "Refrescar GET" → alerta roja **`401` "Requiere iniciar sesión con JWT"**.
4. **Login JWT** con `admin / admin123` (credenciales rápidas) → la tabla carga → **`200`**. Opcional: "Copiar Bearer Token" y usarlo en Postman.
5. **Cambiar a la Opción 2** (volver a comentar la 1 y descomentar la 2) → login JWT con **`operador.api / operador123`** → la lista carga (`200`), pero **DELETE** de un tratamiento → alerta **`403` "Tu grupo no tiene permiso para esta acción"**. Con `admin` el DELETE sí funciona (`204`).
6. Al terminar, **volver a comentar** las líneas de `@permission_classes`.

> Ojo: si se abre `/api/tratamientos/` directamente en el navegador estando conectado al sitio, DRF usa la **sesión** (SessionAuthentication) y no pide token. Para mostrar el `401` usar `/api-cliente/` o Postman, que dependen solo del JWT.

## Tests

```powershell
python manage.py test
```

Incluye pruebas de la API (GET/POST/PUT/PATCH/DELETE, arancel negativo, token JWT y `403` del grupo limitado) en `apps/core/tests.py`.

## Integrantes

- Francisco Josué Briones Contreras
- Mauricio Agustín Manterola López