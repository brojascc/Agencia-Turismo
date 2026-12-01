from django.shortcuts import get_object_or_404, render
from .models import Experiencia, Categoria

# Create your views here.

def Turismo(request):
    return render(request, 'core/agencia.html')

def Experiencias(request):
    Experiencias = Experiencia.objects.filter(estado_publicacion=True).prefetch_related("categorias")

    data = {
        'Experiencias': Experiencias,
    }
    return render(request, 'core/experiencias.html', data)

def Experiencia_detalle(request, pk):
    experiencia = get_object_or_404(Experiencia, pk=pk, estado_publicacion=True)
    return render(request, "core/experiencia_detalle.html", {"Experiencia": experiencia})
