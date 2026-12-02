# API de experiencias

La aplicación está exponiendo una API pública de solo lectura con Django REST Framework para consultar experiencias publicadas.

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
