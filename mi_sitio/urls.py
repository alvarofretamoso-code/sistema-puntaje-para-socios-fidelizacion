"""
URL configuration for mi_sitio project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from core import views
from core.views import login
from django.contrib.auth.views import LogoutView, LoginView
from core import views
urlpatterns = [
    path('admin/', admin.site.urls),
    path("", LoginView.as_view(template_name='login.html'), name="login"),
    path("panel/", views.home, name='home'),
    path("agregar_socios/", views.agregar_socio, name="agregar_socios"),
    path("campania/", views.campania, name="campania"),
    path("sumar_puntos/", views.sumar_puntos, name="sumar_puntos"),
    path("canjear_puntos/", views.canjear_puntos, name="canjear_puntos"),
    path("ver_socios/", views.ver_socios, name="ver_socios"),
    path("crear_usuario/", views.crear_usuario, name="crear_usuario"),
    path("ver_historico_canjes/", views.ver_historico_canjes, name="ver_historico_canjes"),
    path("ver_historico_puntos/", views.ver_historico_puntos, name="ver_historico_puntos"),
    path("error_no_c/", views.error_no_c, name="error_no_c"),
    path('des_campania/<int:id_campania>/', views.des_campania, name='des_campania'),
    path('consulta_socio/', views.consulta_socio, name='consulta_socio'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('des_socio/<int:id_socio>/', views.des_socio, name='des_socio'),
    path('sumatoria/<int:id_socio>/', views.sumatoria, name='sumatoria'),
    path('canje/<int:id_socio>/', views.canje, name='canje')
]