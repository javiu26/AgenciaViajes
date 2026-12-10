
from django.db import models
from django.conf import settings


class Destino(models.Model):
    nombre = models.CharField(max_length=100)
    pais = models.CharField(max_length=100)
    precio = models.IntegerField()
    cupos = models.IntegerField()
    descripcion = models.TextField()

    def __str__(self):
        return self.nombre


class SesionUsuario(models.Model):
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sesiones'
    )
    token_id = models.CharField(max_length=255, unique=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_expiracion = models.DateTimeField()
    revocada = models.BooleanField(default=False)

    def __str__(self):
        return f"Sesión de {self.usuario.username}"
