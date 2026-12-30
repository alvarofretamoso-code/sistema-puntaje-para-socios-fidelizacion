from decimal import Decimal
import string
import random
from django.db import models
from django.contrib.auth.models import User

# Create your models here.


class Clientes(models.Model):
    usuario = models.OneToOneField(User, on_delete=models.CASCADE)
    dni_cliente = models.IntegerField(unique = True)
    nombre_local_cliente = models.CharField(max_length=100)
    email_cliente = models.CharField(max_length=100, unique = True)
    celular_cliente = models.CharField(max_length=100)
    fecha_alta = models.DateTimeField(auto_now_add=True)
    activo = models.BooleanField(default=True)
    eliminado = models.BooleanField(default=False)
    def __str__(self):
        return f"{self.nombre_local_cliente} - {self.usuario.username}"

class Socios(models.Model):
    id_cliente = models.ForeignKey(Clientes, on_delete=models.CASCADE)
    dni_socio = models.IntegerField()
    nombre_socio = models.CharField(max_length=100)
    apellido_socio = models.CharField(max_length=100)
    email_socio = models.CharField(max_length=100)
    celular_socio = models.CharField(max_length=100)
    fecha_alta = models.DateTimeField(auto_now_add=True)
    activo = models.BooleanField(default=True)
    eliminado = models.BooleanField(default=False)
    puntos = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    codigo_socio = models.CharField(max_length=6, unique=True, editable=False, null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['id_cliente', 'dni_socio'],
                name='unique_socio_dni_por_cliente',
            ),
            models.UniqueConstraint(
                fields=['id_cliente', 'email_socio'],
                name='unique_socio_email_por_cliente',
            ),
        ]

    def generar_codigo_unico(self):
        caracteres = string.ascii_uppercase + string.digits
        while True:
            codigo = ''.join(random.choices(caracteres, k=6))
            # Ojo: Usamos el nombre de la clase para filtrar
            if not Socios.objects.filter(codigo_socio=codigo).exists():
                return codigo

    def save(self, *args, **kwargs):
        # Si el objeto es nuevo y no tiene código todavía...
        if not self.codigo_socio:
            self.codigo_socio = self.generar_codigo_unico()
        
        super().save(*args, **kwargs)


class Campanias (models.Model):
    id_cliente = models.ForeignKey(Clientes, on_delete = models.CASCADE)
    nombre_campania = models.CharField (max_length = 100)
    puntos_por_compra = models.FloatField()
    peso_por_puntos = models.FloatField()
    activo = models.BooleanField(default=True)
    eliminado = models.BooleanField(default=False)
    activa = models.BooleanField(default=True)
    fecha_alta = models.DateTimeField(auto_now_add=True)

class Transacciones(models.Model):
    dni_socio = models.ForeignKey(Socios, on_delete = models.CASCADE)
    total_compra = models.FloatField()
    puntos_sumados = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0'))
    fecha_transaccion = models.DateTimeField(auto_now_add=True)
    activo = models.BooleanField(default=True)
    eliminado = models.BooleanField(default=False)
    id_cliente = models.ForeignKey(Clientes, on_delete=models.CASCADE, null=True, blank=True)
    nombre_campania = models.ForeignKey(Campanias, on_delete=models.CASCADE, null=True, blank=True)
    

class Canjes (models.Model):
    id_cliente = models.ForeignKey(Clientes, on_delete=models.CASCADE, null=True, blank=True)
    dni_socio = models.ForeignKey(Socios, on_delete = models.CASCADE)
    puntos_canjeados = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0'))
    dinero_descuento = models.FloatField()
    fecha_transaccion = models.DateTimeField(auto_now_add=True)
    nombre_campania = models.ForeignKey(Campanias, on_delete = models.CASCADE)
