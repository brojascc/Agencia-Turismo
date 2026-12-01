import json
import logging
import math
from datetime import timedelta
from http.client import HTTPException
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import urlopen
import ssl
import certifi

from django.utils import timezone


logger = logging.getLogger(__name__)

WEATHER_CONDITIONS = {
    0: "Despejado",
    1: "Mayormente despejado",
    2: "Parcialmente nublado",
    3: "Nublado",
    45: "Niebla",
    48: "Niebla con escarcha",
    51: "Llovizna ligera",
    53: "Llovizna moderada",
    55: "Llovizna intensa",
    56: "Llovizna helada ligera",
    57: "Llovizna helada intensa",
    61: "Lluvia ligera",
    63: "Lluvia moderada",
    65: "Lluvia intensa",
    66: "Lluvia helada ligera",
    67: "Lluvia helada intensa",
    71: "Nevada ligera",
    73: "Nevada moderada",
    75: "Nevada intensa",
    77: "Granizo pequeño",
    80: "Chubascos ligeros",
    81: "Chubascos moderados",
    82: "Chubascos violentos",
    85: "Chubascos de nieve ligeros",
    86: "Chubascos de nieve intensos",
    95: "Tormenta",
    96: "Tormenta con granizo ligero",
    99: "Tormenta con granizo intenso",
}


def _coordinates(experiencia):
    try:
        latitud, longitud = (
            float(coordenada.strip())
            for coordenada in experiencia.coordenadas.split(",")
        )
    except (AttributeError, TypeError, ValueError):
        return None

    if (
        not math.isfinite(latitud)
        or not math.isfinite(longitud)
        or not -90 <= latitud <= 90
        or not -180 <= longitud <= 180
    ):
        return None
    return latitud, longitud


def get_weather_forecast(experiencia, hoy=None):
    hoy = hoy or timezone.localdate()
    if experiencia.fecha < hoy or experiencia.fecha > hoy + timedelta(days=14):
        return None

    coordenadas = _coordinates(experiencia)
    if coordenadas is None:
        return None

    parametros = urlencode(
        {
            "latitude": coordenadas[0],
            "longitude": coordenadas[1],
            "daily": "temperature_2m_min,temperature_2m_max,weather_code",
            "timezone": "auto",
            "start_date": experiencia.fecha.isoformat(),
            "end_date": experiencia.fecha.isoformat(),
        }
    )

    contexto = ssl.create_default_context(cafile=certifi.where())
    url = f"https://api.open-meteo.com/v1/forecast?{parametros}"

    try:
        with urlopen(url, timeout=5, context=contexto) as respuesta:
            datos = json.loads(respuesta.read())
        diario = datos["daily"]
        indice = diario["time"].index(experiencia.fecha.isoformat())
        minima = diario["temperature_2m_min"][indice]
        maxima = diario["temperature_2m_max"][indice]
        codigo = diario["weather_code"][indice]
        condicion = WEATHER_CONDITIONS.get(int(codigo))
        if minima is None or maxima is None or condicion is None:
            return None
        return {
            "temperatura_minima": minima,
            "temperatura_maxima": maxima,
            "condicion": condicion,
        }
    except (
        URLError,
        HTTPException,
        TimeoutError,
        OSError,
        ValueError,
        KeyError,
        TypeError,
        IndexError,
    ) as error:
        logger.warning(
            "No se pudo obtener el pronóstico para la experiencia %s: %s",
            experiencia.pk,
            error,
        )
        return None
