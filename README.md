# Agencia Turismo

Aplicación web desarrollada con Django para publicar experiencias turísticas, consultar pronósticos, reservar cupos y cancelar reservas. También expone una API pública de solo lectura con Django REST Framework.

## Integrantes

- Mathias Luna
- Benjamin Rojas
- Benjamin Santibañez

## Tecnologías

- Python
- Django 5.2 o superior
- Django REST Framework
- SQLite
- Bootstrap

## Requisitos

- Python 3.10 o superior
- `pip`
- Acceso a internet para cargar los pronósticos meteorológicos de Open-Meteo

## Instalación

1. Clonar el repositorio y entrar al directorio del proyecto:

   ```powershell
   git clone https://github.com/brojascc/Agencia-Turismo.git
   cd Agencia-Turismo
   ```

2. Crear y activar un entorno virtual:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   Si PowerShell bloquea la activación, ejecutar una vez:

   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   ```

   También puede activarse con:

   ```powershell
   .\.venv\Scripts\activate.bat
   ```

3. Instalar las dependencias:

   ```powershell
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```

## Configuración

La aplicación usa SQLite mediante `db.sqlite3`; la configuración predeterminada se encuentra en `AgenciaTurismo/settings.py`.

En un entorno local no se requieren variables adicionales. Para desarrollo deben mantenerse los valores:

```python
DEBUG = True
ALLOWED_HOSTS = []
```

Para producción se deben reemplazar la clave secreta, activar `ALLOWED_HOSTS` y desactivar `DEBUG`.

Preparar la base de datos:

```powershell
python manage.py migrate
```

Crear un usuario administrador para entrar al panel `/admin/`:

```powershell
python manage.py createsuperuser
```

## Preparación de datos de demostración

Existe una base SQLite incluida en el repositorio. Después de instalar y migrar, puede usarse tal como está o prepararse desde el panel de administración.

### Preparación mediante el panel de administración

1. Ejecutar `python manage.py runserver`.
2. Abrir `http://127.0.0.1:8000/admin/`.
3. Iniciar sesión con el superusuario creado.
4. Crear al menos una categoría para cada clasificación que se quiera mostrar.
5. Crear experiencias con:
   - Nombre y descripción.
   - Ubicación y coordenadas en formato `latitud,longitud`.
   - Imagen mediante una URL pública.
   - Fecha entre hoy y los próximos 14 días para mostrar el pronóstico.
   - Duración y precio.
   - Capacidad máxima.
   - Estado de publicación activado.
   - Una o más categorías asociadas.
6. Guardar los cambios.

### Preparación automática con datos de ejemplo

El siguiente procedimiento reemplaza las categorías y experiencias existentes y crea un usuario de demostración con reservas no necesarias. Ejecutarlo únicamente en una base de demostración.

```powershell
python manage.py shell
```

Dentro de la consola interactiva:

```python
from datetime import timedelta
from django.contrib.auth.models import User
from django.utils import timezone
from core.models import Categoria, Experiencia

Experiencia.objects.all().delete()
Categoria.objects.all().delete()

naturaleza = Categoria.objects.create(
    nombre="Naturaleza",
    descripcion="Actividades en entornos naturales.",
)
aventura = Categoria.objects.create(
    nombre="Aventura",
    descripcion="Experiencias de mayor intensidad.",
)
cultura = Categoria.objects.create(
    nombre="Cultura",
    descripcion="Recorridos y actividades culturales.",
)

hoy = timezone.localdate()

trekking = Experiencia.objects.create(
    nombre="Trekking circuito W",
    descripcion="Recorrido guiado por el parque.",
    ubicacion="Parque Nacional Torres del Paine, Magallanes",
    coordenadas="-50.9423,-73.4068",
    imagen="https://images.unsplash.com/photo-1464822759023-fed622ff2c3b",
    fecha=hoy + timedelta(days=3),
    duracion=timedelta(hours=72),
    precio=38000,
    capacidad_max=25,
    estado_publicacion=True,
)
trekking.categorias.set([naturaleza, aventura])

city_tour = Experiencia.objects.create(
    nombre="City tour patrimonial",
    descripcion="Recorrido por los principales hitos históricos de la ciudad.",
    ubicacion="Valparaíso, Región de Valparaíso",
    coordenadas="-33.0458,-71.6197",
    imagen="https://images.unsplash.com/photo-1589909202802-8f4aadce1849",
    fecha=hoy + timedelta(days=5),
    duracion=timedelta(hours=4),
    precio=24000,
    capacidad_max=18,
    estado_publicacion=True,
)
city_tour.categorias.set([cultura])

kayak = Experiencia.objects.create(
    nombre="Kayak al amanecer",
    descripcion="Paseo guiado en kayak durante el amanecer.",
    ubicacion="Puerto Varas, Región de Los Lagos",
    coordenadas="-41.3178,-72.9827",
    imagen="https://images.unsplash.com/photo-1544551763-46a013bb70d5",
    fecha=hoy + timedelta(days=7),
    duracion=timedelta(hours=3),
    precio=42000,
    capacidad_max=12,
    estado_publicacion=True,
)
kayak.categorias.set([naturaleza, aventura])

if not User.objects.filter(username="turista_demo").exists():
    User.objects.create_user(
        username="turista_demo",
        password="Demo2026!",
        email="turista@example.com",
    )

exit()
```

Credenciales de demostración:

- Usuario: `turista_demo`
- Contraseña: `Demo2026!`

El usuario administrador se administra con las credenciales que se definieron mediante `createsuperuser`.

## Ejecución

Iniciar el servidor de desarrollo:

```powershell
python manage.py runserver
```

Después abrir:

- Sitio: `http://127.0.0.1:8000/`
- Experiencias: `http://127.0.0.1:8000/experiencias/`
- Administración: `http://127.0.0.1:8000/admin/`
- Login: `http://127.0.0.1:8000/login/`
- Mis reservas: `http://127.0.0.1:8000/mis-reservas/`
- API: `http://127.0.0.1:8000/api/experiencias/`

Para detener el servidor, pulsar `Ctrl+C` en la terminal.

## Flujo de demostración

1. Ingresar a `/experiencias/`.
2. Filtrar por nombre, categoría, ubicación, fecha o disponibilidad.
3. Abrir una experiencia.
4. Iniciar sesión con `turista_demo` o con otro usuario registrado.
5. Reservar una cantidad válida dentro de los cupos disponibles.
6. Revisar la reserva en `/mis-reservas/`.
7. Cancelar la reserva si se desea comprobar el flujo completo.
8. Consultar `/api/experiencias/` y `/api/experiencias/<id>/`.

## Pruebas

Ejecutar las pruebas del proyecto:

```powershell
python manage.py test
```

## API de experiencias

## Endpoints

| Endpoint | Método | Parámetros | Resultado |
|---|---|---|---|
| `/api/experiencias/` | `GET` | `categoria` (opcional, identificador numérico) | Lista las experiencias publicadas. |
| `/api/experiencias/<id>/` | `GET` | `id` en la URL (entero) | Devuelve una experiencia publicada. |

La API no requiere iniciar sesión. Ambos endpoints admiten únicamente `GET`; los demás métodos responden con `405 Method Not Allowed`.

## Ejemplos

Consultar todas las experiencias:

```http
GET http://localhost:8000/api/experiencias/
```

Filtrar por categoría:

```http
GET http://localhost:8000/api/experiencias/?categoria=1
```

Consultar una experiencia:

```http
GET http://localhost:8000/api/experiencias/11/
```

La lista responde con un arreglo y el detalle con un objeto. Cada experiencia incluye sus datos y categorías:

```json
[
  {
    "id": 11,
    "nombre": "Trekking circuito W",
    "descripcion": "Recorrido guiado por el parque.",
    "ubicacion": "Parque Nacional Torres del Paine, Magallanes",
    "coordenadas": "-50.9423,-73.4068",
    "imagen": "https://example.com/trekking.jpg",
    "fecha": "2026-12-16",
    "duracion": "3 00:00:00",
    "precio": "38000",
    "capacidad_max": 25,
    "categorias": [
      {
        "id": 1,
        "nombre": "Naturaleza",
        "descripcion": "Actividades en entornos naturales."
      }
    ]
  }
]
```

Si `categoria` no es numérica, se responde con `400 Bad Request`:

```json
{
  "detail": "El parámetro categoria debe ser un identificador numérico."
}
```

Cuando el identificador no corresponde a una experiencia publicada, el detalle responde con `404 Not Found`.
