from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Categoria, Experiencia, Reserva


class ExperienciasCatalogoTests(TestCase):
    def setUp(self):
        self.hoy = timezone.localdate()
        self.aventura = Categoria.objects.create(nombre="Aventura")
        self.cultura = Categoria.objects.create(nombre="Cultura")
        self.trekking = self.crear_experiencia(
            "Trekking Laguna",
            "Parque Torres del Paine, Magallanes",
            self.hoy + timedelta(days=5),
            self.aventura,
        )

    def crear_experiencia(self, nombre, ubicacion, fecha, categoria, capacidad=2):
        experiencia = Experiencia.objects.create(
            nombre=nombre,
            descripcion=f"Descripción de {nombre}",
            ubicacion=ubicacion,
            coordenadas="-50.9423,-73.4068",
            imagen="https://example.com/experiencia.jpg",
            fecha=fecha,
            duracion=timedelta(hours=2),
            precio=50000,
            capacidad_max=capacidad,
            estado_publicacion=True,
        )
        experiencia.categorias.add(categoria)
        return experiencia

    def test_catalog_filters_by_search_category_location_and_date(self):
        self.crear_experiencia(
            "Trekking Laguna",
            "Otra región",
            self.trekking.fecha,
            self.aventura,
        )
        self.crear_experiencia(
            "Trekking Laguna",
            self.trekking.ubicacion,
            self.trekking.fecha,
            self.cultura,
        )
        self.crear_experiencia(
            "Trekking Laguna",
            self.trekking.ubicacion,
            self.hoy + timedelta(days=6),
            self.aventura,
        )

        response = self.client.get(
            reverse("Experiencias"),
            {
                "q": "laguna",
                "categoria": self.aventura.pk,
                "ubicacion": "Torres del Paine",
                "fecha": self.trekking.fecha.isoformat(),
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            list(response.context["Experiencias"].values_list("pk", flat=True)),
            [self.trekking.pk],
        )

    def test_available_filter_excludes_sold_out_and_past_experiences(self):
        agotada = self.crear_experiencia(
            "Excursión agotada",
            "Torres del Paine",
            self.hoy + timedelta(days=4),
            self.aventura,
            capacidad=1,
        )
        pasada = self.crear_experiencia(
            "Excursión pasada",
            "Torres del Paine",
            self.hoy - timedelta(days=1),
            self.aventura,
        )
        usuario = get_user_model().objects.create_user(
            username="turista",
            password="clave-segura",
        )
        Reserva.objects.create(
            usuario=usuario,
            experiencia=agotada,
            cantidad=1,
            estado="confirmada",
        )

        response = self.client.get(reverse("Experiencias"), {"disponibles": "on"})

        ids = list(response.context["Experiencias"].values_list("pk", flat=True))
        self.assertIn(self.trekking.pk, ids)
        self.assertNotIn(agotada.pk, ids)
        self.assertNotIn(pasada.pk, ids)

    @patch("core.views.get_weather_forecast")
    def test_detail_shows_weather_forecast_below_reservation(self, get_forecast):
        pronostico = {
            "condicion": "Despejado",
            "temperatura_minima": 8,
            "temperatura_maxima": 18,
        }
        get_forecast.return_value = pronostico

        response = self.client.get(
            reverse("Experiencia_detalle", args=[self.trekking.pk])
        )

        self.assertEqual(response.context["Pronostico"], pronostico)
        self.assertContains(response, "Pronóstico del clima")
        self.assertContains(response, "Despejado")
        html = response.content.decode()
        self.assertLess(
            html.index("Reservar experiencia"),
            html.index("Pronóstico del clima"),
        )
        get_forecast.assert_called_once_with(self.trekking, hoy=self.hoy)
