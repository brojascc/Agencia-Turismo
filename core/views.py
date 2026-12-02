from datetime import timedelta

from django.db.models import (
    Case,
    F,
    IntegerField,
    OuterRef,
    Q,
    Subquery,
    Sum,
    Value,
    When,
)
from django.db.models.functions import Coalesce, Greatest
from django.shortcuts import get_object_or_404, render, redirect
from django.utils import timezone
from rest_framework.permissions import AllowAny
from rest_framework.renderers import JSONRenderer
from rest_framework.response import Response
from rest_framework.views import APIView

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .forms import FiltroExperienciasForm
from .models import Experiencia, Reserva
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
    hoy = timezone.localdate()
    filtros = FiltroExperienciasForm(request.GET or None)
    reservas_confirmadas = (
        Reserva.objects.filter(
            experiencia_id=OuterRef("pk"),
            estado="confirmada",
        )
        .order_by()
        .values("experiencia_id")
        .annotate(total=Sum("cantidad"))
        .values("total")[:1]
    )
    cupos_calculados = Greatest(
        F("capacidad_max")
        - Coalesce(
            Subquery(reservas_confirmadas, output_field=IntegerField()),
            Value(0),
        ),
        Value(0),
        output_field=IntegerField(),
    )
    experiencias = (
        Experiencia.objects.filter(estado_publicacion=True)
        .annotate(
            cupos_catalogo=Case(
                When(fecha__gte=hoy, then=cupos_calculados),
                default=Value(0),
                output_field=IntegerField(),
            )
        )
        .prefetch_related("categorias")
        .order_by("fecha", "nombre")
    )

    if filtros.is_valid():
        criterios = filtros.cleaned_data
        if criterios["q"]:
            experiencias = experiencias.filter(
                Q(nombre__icontains=criterios["q"])
                | Q(descripcion__icontains=criterios["q"])
                | Q(ubicacion__icontains=criterios["q"])
            )
        if criterios["categoria"]:
            experiencias = experiencias.filter(categorias=criterios["categoria"])
        if criterios["ubicacion"]:
            experiencias = experiencias.filter(
                ubicacion__icontains=criterios["ubicacion"]
            )
        if criterios["fecha"]:
            experiencias = experiencias.filter(fecha=criterios["fecha"])
        if criterios["disponibles"]:
            experiencias = experiencias.filter(cupos_catalogo__gt=0)

    return render(
        request,
        "core/experiencias.html",
        {"Experiencias": experiencias, "Filtros": filtros, "hoy": hoy},
    )

def Experiencia_detalle(request, pk):
    experiencia = get_object_or_404(Experiencia, pk=pk, estado_publicacion=True)
    hoy = timezone.localdate()
    pronostico = get_weather_forecast(experiencia, hoy=hoy)
    return render(
        request,
        "core/experiencia_detalle.html",
        {
            "Experiencia": experiencia,
            "Pronostico": pronostico,
            "fecha_maxima_pronostico": hoy + timedelta(days=14),
        },
    )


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


@login_required
@require_POST
def reservar_experiencia(request, pk):
    experiencia = get_object_or_404(Experiencia, pk=pk, estado_publicacion=True)

    try:
        cantidad = int(request.POST.get("cantidad", 1))
    except (TypeError, ValueError):
        cantidad = 0

    if not experiencia.es_reservable:
        messages.error(request, "Esta experiencia ya no está disponible para reservar.")
        return redirect("Experiencia_detalle", pk=pk)

    if cantidad < 1:
        messages.error(request, "Debes reservar al menos 1 cupo.")
        return redirect("Experiencia_detalle", pk=pk)

    if cantidad > experiencia.cupos_disponibles:
        messages.error(
            request,
            f"Solo quedan {experiencia.cupos_disponibles} cupos disponibles para esta experiencia.",
        )
        return redirect("Experiencia_detalle", pk=pk)

    Reserva.objects.create(
        usuario=request.user,
        experiencia=experiencia,
        cantidad=cantidad,
        estado="confirmada",
    )
    messages.success(request, f"¡Reserva confirmada para {experiencia.nombre} ({cantidad} cupo/s)!")
    return redirect("Mis_reservas")

@login_required
def Mis_reservas(request):
    reservas = Reserva.objects.filter(usuario=request.user).select_related("experiencia").order_by("-fecha_reserva")
    return render(request, "core/mis_reservas.html", {"reservas": reservas})

@login_required
@require_POST
def cancelar_reserva(request, pk):
    reserva = get_object_or_404(Reserva, pk=pk, usuario=request.user)
    if reserva.estado == "confirmada":
        reserva.estado = "cancelada"
        reserva.save()
        messages.success(request, f"Reserva para {reserva.experiencia.nombre} cancelada.")
    return redirect("Mis_reservas")