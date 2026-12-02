from django.db import models
from django.conf import settings
from django.utils import timezone 

# Create your models here.
class Categoria(models.Model):
    nombre = models.CharField(max_length=50, unique=True)
    descripcion = models.TextField(blank=True)
    def __str__(self):
        return self.nombre

class Experiencia(models.Model):
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField()
    ubicacion = models.CharField(max_length=200)
    coordenadas = models.CharField(max_length=50, blank=True)  
    imagen = models.URLField(max_length=500)
    fecha = models.DateField()
    duracion = models.DurationField()
    precio = models.DecimalField(max_digits=20, decimal_places=0)
    capacidad_max = models.PositiveIntegerField()
    estado_publicacion = models.BooleanField(default=False)
    categorias = models.ManyToManyField(Categoria, related_name="experiencias")

    def __str__(self):
        return self.nombre

    @property
    def cupos_disponibles(self):
        usados = (
            self.reservas.filter(estado="confirmada")
            .aggregate(total=models.Sum("cantidad"))["total"]
            or 0
        )
        return max(self.capacidad_max - usados, 0)

    @property
    def es_reservable(self):
        return self.estado_publicacion and self.fecha >= timezone.localdate()

class Reserva(models.Model):
    cantidad = models.PositiveIntegerField(default=1)
    estado = models.CharField(choices=[('confirmada', 'Confirmada'), ('cancelada', 'Cancelada')], default='confirmada', max_length=20)
    fecha_reserva = models.DateTimeField(auto_now_add=True)
    experiencia = models.ForeignKey(on_delete=models.CASCADE, related_name='reservas', to='core.experiencia')
    usuario = models.ForeignKey(on_delete=models.CASCADE, related_name='reservas', to=settings.AUTH_USER_MODEL)

    @property
    def costo_total(self):
        return self.cantidad * self.experiencia.precio
