from django.db import models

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
