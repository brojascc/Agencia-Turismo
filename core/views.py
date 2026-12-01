from datetime import timedelta

from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from rest_framework.permissions import AllowAny
from rest_framework.renderers import JSONRenderer
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Experiencia
from .serializers import ExperienciaSerializer
from .weather import get_weather_forecast

# Create your views here.

def Turismo(request):
    hoy = timezone.localdate()
    experiencias = list(
        Experiencia.objects.filter(
            estado_publicacion=True,
            fecha__gte=hoy,
            fecha__lte=hoy + timedelta(days=14),
        ).prefetch_related("categorias").order_by("fecha")
    )
    for experiencia in experiencias:
        experiencia.pronostico = get_weather_forecast(experiencia, hoy=hoy)

    return render(request, 'core/agencia.html', {'Experiencias_proximas': experiencias})

def Contacto(request):
    return render(request, 'core/contacto.html')

def Experiencias(request):
    Experiencias = Experiencia.objects.filter(estado_publicacion=True).prefetch_related("categorias")

    data = {
        'Experiencias': Experiencias,
    }
    return render(request, 'core/experiencias.html', data)

def Experiencia_detalle(request, pk):
    experiencia = get_object_or_404(Experiencia, pk=pk, estado_publicacion=True)
    return render(request, "core/experiencia_detalle.html", {"Experiencia": experiencia})


class ReadOnlyJSONAPIView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    renderer_classes = [JSONRenderer]
    http_method_names = ["get"]


class ExperienciasAPI(ReadOnlyJSONAPIView):
    def get(self, request):
        experiencias = Experiencia.objects.filter(
            estado_publicacion=True
        ).prefetch_related("categorias").order_by("pk")
        categoria = request.query_params.get("categoria")
        if categoria is not None:
            if not categoria.isdecimal():
                return Response(
                    {"detail": "El parámetro categoria debe ser un identificador numérico."},
                    status=400,
                )
            experiencias = experiencias.filter(categorias__pk=int(categoria))

        return Response(ExperienciaSerializer(experiencias, many=True).data)


class ExperienciaAPI(ReadOnlyJSONAPIView):
    def get(self, request, pk):
        experiencia = get_object_or_404(
            Experiencia.objects.prefetch_related("categorias"),
            pk=pk,
            estado_publicacion=True,
        )
        self.check_object_permissions(request, experiencia)
        return Response(ExperienciaSerializer(experiencia).data)
