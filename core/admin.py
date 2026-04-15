from django.contrib import admin
from .models import Socios, Campanias, Transacciones, Clientes

admin.site.register(Socios)
admin.site.register(Campanias)
admin.site.register(Transacciones)
admin.site.register(Clientes)