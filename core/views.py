from decimal import Decimal, InvalidOperation
import io
from django.shortcuts import render, redirect, get_object_or_404
from .models  import Socios, Campanias, Canjes, Transacciones
from .form import ClienteRegistroForm, UserRegistroForm
from django.db import IntegrityError, transaction
from django.contrib import messages
from django.contrib.auth.views import LoginView
from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.db.models import Q, CharField, Sum
from django.db.models.functions import Cast 
from django.http import HttpResponse
from mi_sitio.db_manager import consulta_historico_canjes, consulta_historico_puntos, consulta_reporte_socios

CONSULTA_MAX_INTENTOS = 10
CONSULTA_VENTANA_SEGUNDOS = 300


def _parse_decimal(valor):
    try:
        numero = Decimal(str(valor).strip().replace(',', '.'))
    except (InvalidOperation, AttributeError, TypeError, ValueError):
        return None
    if not numero.is_finite():
        return None
    return numero


def _get_client_ip(request):
    forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
    if forwarded:
        return forwarded.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', 'unknown')


#--funcion de crear usuario(cliente)
def crear_usuario(request):
    if request.method == "POST":
        u_form = UserRegistroForm(request.POST)
        c_form = ClienteRegistroForm(request.POST)

        if u_form.is_valid() and c_form.is_valid():
            try:
                with transaction.atomic():
                    user = u_form.save(commit=False)
                    user.set_password(u_form.cleaned_data['password'])
                    user.save()

                    cliente = c_form.save(commit=False)
                    cliente.usuario = user
                    cliente.save()
            except IntegrityError:
                messages.error(request, "El usuario o el local ya se encuentran registrados.")
            else:
                return redirect('login')
    else:
        u_form = UserRegistroForm()
        c_form = ClienteRegistroForm()
    

    return render(request, 'registro.html', {
        'u_form': u_form,
        'c_form': c_form
    })


#--funcion back del home
@login_required
def home (request):
    campania_activa = Campanias.objects.filter(id_cliente=request.user.clientes, activa=True).first()

    #--define la vista con o sin campaña activa
    if campania_activa:
        campania_activa_nombre = campania_activa.nombre_campania
        nombre_campania = campania_activa_nombre
    else:
        nombre_campania = "Sin campaña activa"
    

    cantidad_socios = Socios.objects.filter(id_cliente=request.user.clientes, activo=True).count()

    #-- suma total de puntos otorgados
    consulta_trans_filtrada = Transacciones.objects.filter(id_cliente=request.user.clientes)
    consulta_trans_filtrada_final = consulta_trans_filtrada.aggregate(total=Sum('puntos_sumados'))
    suma_totales_puntos = consulta_trans_filtrada_final['total'] or 0

    #--suma total de descuentos otorgados
    consulta_canjes_filtrada = Canjes.objects.filter(id_cliente=request.user.clientes)
    consulta_canjes_filtrada_final = consulta_canjes_filtrada.aggregate(total=Sum('dinero_descuento'))
    suma_totales_descuentos = Decimal(consulta_canjes_filtrada_final['total'] or 0).quantize(Decimal('0.01'))




    return render (request, 'home.html', {
        'total_agregados':cantidad_socios,
        'campania':nombre_campania,
        'total_puntos': suma_totales_puntos,
        'total_descuentos': suma_totales_descuentos,
        'campania_activa': campania_activa is not None
    })

#--funcion de agregar socio (cliente -> agrega ->socio)
@login_required
def agregar_socio (request):
    if request.method == "POST":
        try:
            nombre = request.POST.get('nombre_input')
            apellido = request.POST.get('apellido_input')
            dni = request.POST.get('dni_input')
            email = request.POST.get('email_input')
            celular = request.POST.get('celular_input')
            id_cliente_id = request.user.clientes

            nuevo_socio = Socios (
                nombre_socio = nombre,
                apellido_socio = apellido,
                dni_socio = dni,
                email_socio = email,
                celular_socio = celular,
                id_cliente = id_cliente_id
            )
            
            nuevo_socio.save()

            ##-- los mensajes se guardan en caché, es necesario llamarlos desde HTML
            messages.success(request, f"¡El socio {nombre} se guardo correctamente!")
            print ("exito")
            return redirect('agregar_socios')

        except IntegrityError:
            messages.error(request, f"Error el {dni} o {email} ya se encuentran registrados.")
            print ("error dup")
        except Exception as e:
            messages.error(request, f"Ocurrio un error inesperado {e}")
            print (f"error des {e}")


    return render (request, 'agregar_socios.html', {})


#--funcion de vista de socios (activos= True)
@login_required
def ver_socios(request):
    id_cliente = request.user.clientes.id
    
    if request.GET.get('descargar') == 'excel':
        consulta = consulta_reporte_socios(id_cliente)
        buffer = io.BytesIO()
        consulta.to_excel(buffer, index=False, engine='openpyxl')
        buffer.seek(0)

        response = HttpResponse(
            buffer.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="socios.xlsx"'
        return response

    socios_cliente = Socios.objects.filter(id_cliente=request.user.clientes, activo=True)

    return render (request, "ver_socios.html",{
        'socios': socios_cliente
    })


#--funcion de vista de /campanias 
@login_required
def campania(request):
    campania_activa = Campanias.objects.filter(id_cliente=request.user.clientes, activa=True).first()
    campanias_todas = Campanias.objects.filter(id_cliente=request.user.clientes, activa=True)  
    historial_campanias = Campanias.objects.filter(id_cliente=request.user.clientes)  

    if request.method == "POST":
    #--chequeamos si tiene una campaña activa
        if campania_activa:
            nombre_campaña_actual = campania_activa.nombre_campania
            messages.error(request, f"Ya tenés una campaña activa actualmente, desactivala para poder crear una nueva. Nombre de campaña {nombre_campaña_actual}")
            return redirect ('campania')

        try:
            nombre_campania_ = request.POST.get('campania_input')
            valor_peso= request.POST.get('costo_puntos_input')
            valor_punto = request.POST.get('descuento_pesos_puntos_input')
            id_cliente_id = request.user.clientes

            valor_p_conv = int(valor_peso)
            valor_punt_conve = int(valor_punto)

            if valor_p_conv >0  and valor_punt_conve > 0:
                nueva_campania = Campanias (
                    nombre_campania = nombre_campania_,
                    puntos_por_compra = valor_peso,
                    peso_por_puntos = valor_punto,
                    id_cliente = id_cliente_id
                )
                nueva_campania.save()

                messages.success(request, f"¡La campaña {nombre_campania_} se guardo correctamente!")
                print ("exito")
                return redirect('campania')
            else:
                messages.error(request, f"¡Valores ingresados incorrectos!")
                return redirect('campania')

        except IntegrityError:
            messages.error(request, f"Error")
            print ("error dup")
        except Exception as e:
            messages.error(request, f"Ocurrio un error inesperado {e}")
            print (f"error des {e}")

    return render(request, "campania.html", {
            'tiene_campania_activa': campania_activa is not None,
            'campania_activa': campania_activa,
            'campanias_todas': campanias_todas,
            'historico': historial_campanias
        })

#--funcion de desactivar campaña (campaña -> activa = False)
@login_required
def des_campania (request, id_campania):
    if request.method == 'POST':
        campania_target = get_object_or_404(Campanias, id=id_campania, id_cliente=request.user.clientes)
        campania_target.activa = False
        campania_target.save()
        messages.success(request, "El registro fue desactivado correctamente.")
        return redirect('campania')

    return render (request, "sumar_puntos.html", {})


#--funcion de desactivar socio (socio -> activo = False)
@login_required
def des_socio (request, id_socio):
    if request.method == 'POST':
        socio_target = get_object_or_404(Socios, id=id_socio, id_cliente=request.user.clientes)
        socio_target.activo = False
        socio_target.save()
        messages.success(request, "El socio fue eliminado exitosamente")
        return redirect('ver_socios')

    return render (request, "sumar_puntos.html", {})


#--funcion de suma de puntos a socio (cliente -ingresa monto compra -> calcula total puntos segun tipo de campaña -> suma puntos a socio)
@login_required
def sumatoria (request, id_socio):
    if request.method == 'POST':
        with transaction.atomic():
            campania_activa = Campanias.objects.select_for_update().filter(
                id_cliente=request.user.clientes, activa=True
            ).first()
            if not campania_activa:
                messages.error(request, "No hay una campaña activa para sumar puntos.")
                return redirect('sumar_puntos')

            puntos_socio = get_object_or_404(
                Socios.objects.select_for_update(),
                id=id_socio,
                id_cliente=request.user.clientes,
                activo=True,
            )
            dni = puntos_socio.dni_socio

            monto_gastado = _parse_decimal(request.POST.get('monto_compra'))
            costo_punto = _parse_decimal(campania_activa.puntos_por_compra)

            if monto_gastado is None or monto_gastado <= 0 or costo_punto is None or costo_punto <= 0:
                messages.error(request, "Error. Datos ingresados inválidos")
                return redirect(f'/sumar_puntos/?buscar={dni}')

            total = (monto_gastado / costo_punto).quantize(Decimal('0.01'))
            if total <= 0:
                messages.error(request, "Error. Datos ingresados inválidos")
                return redirect(f'/sumar_puntos/?buscar={dni}')

            puntos_socio.puntos += total
            puntos_socio.save(update_fields=['puntos'])
            Transacciones.objects.create(
                total_compra=float(monto_gastado),
                puntos_sumados=total,
                dni_socio=puntos_socio,
                id_cliente=request.user.clientes,
                nombre_campania=campania_activa,
            )

            messages.success(request, "¡Puntos Sumados correctamente!")
            return redirect(f'/sumar_puntos/?buscar={dni}')

    return redirect('sumar_puntos')



#--funcion de back de /sumar_puntos

@login_required
def sumar_puntos (request):
    campania_activa = Campanias.objects.filter(id_cliente=request.user.clientes, activa=True).first()
    if campania_activa:
        socios_filtrados = None
        consulta = request.GET.get('buscar')
        socios_cliente= Socios.objects.filter(id_cliente = request.user.clientes,activo=True)

        if consulta:
            socios_filtrados = socios_cliente.annotate(
                        dni_socio_txt=Cast('dni_socio', CharField())
                    ).filter(
                        Q(dni_socio_txt__icontains=consulta) |
                        Q(codigo_socio__icontains=consulta)
                    )
        return render (request, "sumar_puntos.html", {
            'socio_seleccionado' : socios_filtrados
        })
    else:         
        return render (request, "error_no_c.html", {
        })

#--funcion de ventana de error
@login_required
def error_no_c (request):
    return render (request, "error_no_c.html", {
        })

#--funcion vista/backend /canjear_puntos
@login_required
def canjear_puntos (request):
    socios_filtrados = None
    valor_un_punto = Decimal('0.00')
    consulta = request.GET.get('buscar', '').strip()
    socios_cliente= Socios.objects.filter(id_cliente = request.user.clientes,activo=True)
    campania_activa = Campanias.objects.filter(id_cliente=request.user.clientes, activa=True).first()

    if campania_activa:
        if consulta:
            socios_filtrados = socios_cliente.annotate(
                        dni_socio_txt=Cast('dni_socio', CharField())
                    ).filter(
                        Q(dni_socio_txt__iexact=consulta) |
                        Q(codigo_socio__iexact=consulta)
                    )
            valor_cien_puntos = _parse_decimal(campania_activa.peso_por_puntos) or Decimal('0')
            valor_un_punto = valor_cien_puntos / Decimal('100')
            socio = socios_filtrados.first()
            if socio:
                total_descuento = Decimal(socio.puntos) * valor_un_punto
                total_des_dec = total_descuento.quantize(Decimal('0.01'))
                return render (request, "canjear_puntos.html", {
                    'socio_seleccionado' : socios_filtrados,
                    'valor_por_punto_en_pesos': valor_un_punto,
                    'total_descuento' : total_des_dec
                })
        return render (request, "canjear_puntos.html", {
        })
    else:         
        return render (request, "error_no_c.html", {
        })


#--funcion de canje de puntos por $ a socio (cliente -ingresa monto puntos a canjear -> calcula total puntos segun tipo de campaña -> resulta total de descueto en $ y resta puntos a bd)
@login_required
def canje (request, id_socio):
    if request.method == 'POST':
        with transaction.atomic():
            campania_activa = Campanias.objects.select_for_update().filter(
                id_cliente=request.user.clientes, activa=True
            ).first()
            if not campania_activa:
                messages.error(request, "No hay una campaña activa para canjear puntos.")
                return redirect('canjear_puntos')

            socio = get_object_or_404(
                Socios.objects.select_for_update(),
                id=id_socio,
                id_cliente=request.user.clientes,
                activo=True,
            )
            dni = socio.dni_socio

            puntos_a_canjear = _parse_decimal(request.POST.get('monto_compra'))
            if puntos_a_canjear is None or puntos_a_canjear <= 0:
                messages.error(request, "Error. Datos ingresados inválidos")
                return redirect(f'/canjear_puntos/?buscar={dni}')

            puntos_a_canjear = puntos_a_canjear.quantize(Decimal('0.01'))
            if puntos_a_canjear <= 0:
                messages.error(request, "Error. Datos ingresados inválidos")
                return redirect(f'/canjear_puntos/?buscar={dni}')

            puntos_socio = socio.puntos
            if puntos_a_canjear <= puntos_socio:
                valor_cien_puntos_campania = _parse_decimal(campania_activa.peso_por_puntos)
                if valor_cien_puntos_campania is None or valor_cien_puntos_campania <= 0:
                    messages.error(request, "Error. Datos de campaña inválidos")
                    return redirect(f'/canjear_puntos/?buscar={dni}')
                descuento_a_realizar = puntos_a_canjear * valor_cien_puntos_campania
                total = descuento_a_realizar/Decimal('100')
                totales =total.quantize(Decimal('0.01'))
                socio.puntos -= puntos_a_canjear
                socio.save(update_fields=['puntos'])
                Canjes.objects.create(
                    puntos_canjeados=puntos_a_canjear,
                    dinero_descuento=float(totales),
                    nombre_campania_id=campania_activa.id,
                    dni_socio=socio,
                    id_cliente=request.user.clientes,
                )

                messages.success(request, f"¡Exito! El socio canjeó {puntos_a_canjear} puntos por un descuento total de ${totales}")
                return redirect(f'/canjear_puntos/?buscar={dni}')
            else:
                messages.error(request, "Puntos insuficientes.")
                return redirect(f'/canjear_puntos/?buscar={dni}')

    return redirect('canjear_puntos')


#--funcion de consulta a historial de canjes
@login_required
def ver_historico_canjes(request):
    id_cliente = request.user.clientes.id
    
    if request.GET.get('descargar') == 'excel':
        consulta = consulta_historico_canjes(id_cliente)
        buffer = io.BytesIO()
        consulta.to_excel(buffer, index=False, engine='openpyxl')
        buffer.seek(0)

        response = HttpResponse(
            buffer.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="historico_canjes.xlsx"'
        return response
    socios_canjes = Socios.objects.filter(id_cliente=request.user.clientes).prefetch_related('canjes_set')
    return render(request, 'ver_historico_canjes.html', {
        "socios_canjes": socios_canjes
    })


#--funcion de consulta a historial de puntos otorgados
@login_required
def ver_historico_puntos(request):
    id_cliente = request.user.clientes.id
    
    if request.GET.get('descargar') == 'excel':
        consulta = consulta_historico_puntos(id_cliente)
        buffer = io.BytesIO()
        consulta.to_excel(buffer, index=False, engine='openpyxl')
        buffer.seek(0)

        response = HttpResponse(
            buffer.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="historico_puntos.xlsx"'
        return response
    
    socios_puntos= Socios.objects.filter(id_cliente=request.user.clientes).prefetch_related('transacciones_set')
    return render (request,'ver_historico_puntos.html', {
        "socios_puntos": socios_puntos
    })


#--funcion de consulta a tabla socios
def consulta_socio(request):
    socio_encontrado = None
    mensaje_error = None
    estado = 200

    if request.method == 'POST':
        clave_intentos = f"consulta_socio_intentos:{_get_client_ip(request)}"
        if cache.add(clave_intentos, 1, timeout=CONSULTA_VENTANA_SEGUNDOS):
            intentos = 1
        else:
            try:
                intentos = cache.incr(clave_intentos)
            except ValueError:
                cache.set(clave_intentos, 1, timeout=CONSULTA_VENTANA_SEGUNDOS)
                intentos = 1

        if intentos > CONSULTA_MAX_INTENTOS:
            mensaje_error = "Demasiados intentos. Esperá unos minutos antes de volver a consultar."
            estado = 429
        else:
            dato_ingresado = (request.POST.get('dato_busqueda') or '').strip()

            if dato_ingresado:
                filtro = Q(codigo_socio__iexact=dato_ingresado)
                if dato_ingresado.isdigit():
                    filtro |= Q(dni_socio=int(dato_ingresado))
                try:
                    socio_encontrado = Socios.objects.get(
                        filtro,
                        activo=True,
                        eliminado=False 
                    )
                except Socios.DoesNotExist:
                    mensaje_error = "No encontramos ningún socio con ese DNI o Código."
                except Socios.MultipleObjectsReturned:
                    mensaje_error = "Hay un problema con tus datos. Por favor, hablá con el cajero."

    return render(request, 'consulta_socio.html', {
        'socio': socio_encontrado,
        'error': mensaje_error
    }, status=estado)




class login (LoginView):
    template_name = 'login.html'
