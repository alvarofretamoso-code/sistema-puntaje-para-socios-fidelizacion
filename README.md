# Sistema de Gestión de Puntos para la Fidelización de Clientes

El sistema de gestión de puntos para la fidelización de clientes tiene como objetivo ser un sistema de gestión compra-puntos / puntos-canje-compra para determinados socios de un local o negocio, administrado por campañas creadas por el el usuario(cliente) del mismo a fin de garantizar la fidelización de éstos.

Sobre esta consigna es que se abarcó el objetivo y desarrollo del sistema a partir de los siguientes principios:

## Principios del Sistema

### Usuarios (Clientes)
* Registran su negocio/local en el sistema.
* Crean campañas.
* Habilitan y eliminan socios.
* Puede registrarse un cliente por email/DNI.

### Campaña
* Define el $precio necesario para sumar 1 punto.
* Valor de $descuento por cada 100 puntos.
* Solo puede haber una campaña vigente.
* Los canjes y transacciones por puntos se realizan sobre la campaña vigente.

### Socios
* Son habilitados por los Usuarios del sistema.
* Pueden existir el mismo socio en distintos locales/negocios.
* Suman puntos por cada compra (según el valor indicado en campaña vigente).
* Canjean puntos por descuentos (según el valor indicado en campaña vigente).
* Pueden consultar sus puntos con su DNI o clave de socio.

---

## Mapa del sitio - Endpoints

| Ruta | Función | Acceso |
| :--- | :--- | :--- |
| `/login` | Iniciar sesión | Clientes |
| `/crear_usuario` | Crear usuario (Cliente) | Público |
| `/home` | Dashboard de inicio con información de: socios totales, campaña activa, puntos otorgados y descuentos realizados. Menú principal | Clientes |
| `/campania` | Crear campaña y visualización de historial de campañas. | Clientes |
| `/agregar_socios` | Ingresar registros de nuevos socios | Clientes |
| `/sumar_puntos` | Suma puntos a los socios. *Habilitado solo si existe campaña activa.* | Clientes |
| `/canjear_puntos` | Canjea $descuentos por los puntos del socio. *Habilitado solo si existe campaña activa.* | Clientes |
| `/gestionar_socios` | Gestión de socios. Descarga de hoja de cálculo de todos los socios. | Clientes |
| `/ver_historico_puntos` | Ver historial de puntos otorgados. Descarga hoja de cálculo con los datos. | Clientes |
| `/ver_historico_canjes` | Ver historial de canjes realizados. Descarga de hoja de cálculo con los datos. | Clientes |
| `/consulta_socios` | Ver puntos total de socio a partir de su DNI o Clave. | Público |

---

## STACK TECNOLÓGICO

### Backend y Framework
* **Python:** Lenguaje principal.
* **Django:** Creación de vistas basadas en funciones, decoradores de autenticación y sistema de formularios.

### Base y Gestión de Datos
* **SQLITE3/POSTGRESQL:** Base de datos relacionales.
* **DJANGO ORM:** Consultas complejas.
* **DB MANAGER:** Capa de persistencia personalizada para consultas históricas.
* **STRING / RANDOM:** Generación de código alfanumérico único por socio.

### Análisis
* **Decimal y Math logic:** Precisión financiera para el sistema de puntajes.
* **IO / HTTPRESPONSE:** Exportar datos y generación de reportes.

---

## SEGURIDAD

### Acceso
Para el uso del sistema es obligatoria la autenticación como **CLIENTE**. Los usuarios no autenticados son redirigidos a `/login`.

### Seguridad de Datos
* **Aislamiento de datos:** Los Clientes solo pueden acceder a la información de sus propios socios, campañas, transacciones y canjes de puntos.

### Socios
* Al registrarse un socio se habilita un código alfanumérico único por registro.
* No se permite el registro del mismo email o DNI de más de un socio por cliente.
* Los puntos del socio siempre inician en 0 y no se permite cargar puntos negativos.
* La búsqueda de información de socio se puede hacer por su DNI o código alfanumérico.

### Campañas
* Solo puede existir una campaña vigente.
* **Cálculo de canje:** El cálculo de canje se realiza en tiempo real a partir de la consulta de información y precios de la campaña activa.

### Auditoría y Trazabilidad
* **Inmutabilidad de Transacciones:** Una vez registrado un canje o una suma de puntos, el registro es permanente para fines de auditoría histórica, vinculando siempre el socio, la campaña vigente y el monto otorgado.

---
### Documentación técnica
* **DER** ![Der](../core/docs/img/DER.png)

* **Modelo Funcional de Sistemas y Procesos** ![MFSP](../core/docs/img/MFSP.png)

---

# Estructura del Proyecto: Gestión de Kiosko

```text
PROYECTO_GESTIÓN_KIOSKO/
├── core/                         # Aplicación principal del sistema
│   ├── documentos/               # Documentación técnica (DER y DFD)
│   │   ├── html/                 # Diagramas en formato web
│   │   └── img/                  # Imágenes de la arquitectura de datos
│   ├── static/core/              # Archivos estáticos de la interfaz
│   │   ├── css/                  # Hojas de estilo por cada módulo
│   │   ├── iconos/               # Iconografía (DNI, Email, Excel, etc.)
│   │   └── graficos/             # Recursos visuales y Favicon
│   ├── templates/                # Vistas HTML (Frontend)
│   ├── forms.py                  # Lógica de formularios de Django
│   ├── models.py                 # Definición de tablas de la DB (ORM)
│   └── views.py                  # Lógica de negocio y controladores
│
├── mi_sitio/                     # Configuración global de Django
│   ├── db_manager.py             # Capa personalizada de persistencia
│   ├── settings.py               # Ajustes, seguridad y base de datos
│   └── urls.py                   # Rutas y Endpoints del servidor
│
├── capturas_de_pantalla/         # Muestras de la aplicación funcional
├── db.sqlite3                    # Base de datos relacional (desarrollo)
├── manage.py                     # Script de administración de Django
└── requirements.txt              # Dependencias del proyecto
```

---

## Capturas de pantalla

![Pantalla de Login](../screenshots/1_login.png)
![Pantalla de Registro](../screenshots/2_registro.png)
![Pantalla de Home sin campaña activa](../screenshots/3_home_sin_camp.png)
![Pantalla de Campaña sin historial](../screenshots/4_camp_sin_hist.png)
![Pantalla de Campaña con historial](../screenshots/5_camp_c_hist.png)
![Pantalla de Home con campaña activa](../screenshots/6_home_c_camp.png)
![Pantalla de Socios](../screenshots/7_socios.png)
![Pantalla de Sumar puntos](../screenshots/8_sumar_puntos.png)
![Pantalla de Historial de puntos](../screenshots/9_hist_puntos.png)
![Pantalla de Canje de puntos](../screenshots/10_canjear_puntos.png)
![Pantalla de Historial de canjes](../screenshots/11_historial_canjes.png)



