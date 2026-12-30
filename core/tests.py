from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from mi_sitio.db_manager import (
    consulta_historico_canjes,
    consulta_historico_puntos,
    consulta_reporte_socios,
)
from .models import Campanias, Canjes, Clientes, Socios, Transacciones

User = get_user_model()


class BaseDatosMixin:
    @classmethod
    def setUpTestData(cls):
        cls.usuario = User.objects.create_user(username='negocio1', password='ClaveSegura123')
        cls.cliente = Clientes.objects.create(
            usuario=cls.usuario,
            dni_cliente=30111222,
            nombre_local_cliente='Heladeria Uno',
            email_cliente='local1@example.com',
            celular_cliente='1111111111',
        )

    def crear_campania(self, **kwargs):
        valores = {
            'id_cliente': self.cliente,
            'nombre_campania': 'Campania Test',
            'puntos_por_compra': 100.0,
            'peso_por_puntos': 100.0,
        }
        valores.update(kwargs)
        return Campanias.objects.create(**valores)

    def crear_socio(self, **kwargs):
        valores = {
            'id_cliente': self.cliente,
            'dni_socio': 40111222,
            'nombre_socio': 'Ana',
            'apellido_socio': 'Gomez',
            'email_socio': 'ana@example.com',
            'celular_socio': '2222222222',
        }
        valores.update(kwargs)
        return Socios.objects.create(**valores)


class RegistroTests(TestCase):
    def datos_registro(self, **kwargs):
        datos = {
            'username': 'negocio1',
            'first_name': 'Juan',
            'last_name': 'Perez',
            'email': 'juan@example.com',
            'password': 'ClaveSegura123',
            'password_confirm': 'ClaveSegura123',
            'dni_cliente': '30111222',
            'nombre_local_cliente': 'Heladeria Uno',
            'email_cliente': 'local1@example.com',
            'celular_cliente': '1111111111',
        }
        datos.update(kwargs)
        return datos

    def test_registro_guarda_email_cliente_y_crea_cliente(self):
        response = self.client.post(reverse('crear_usuario'), self.datos_registro())

        self.assertRedirects(response, reverse('login'))
        usuario = User.objects.get(username='negocio1')
        self.assertTrue(usuario.check_password('ClaveSegura123'))
        self.assertEqual(usuario.clientes.email_cliente, 'local1@example.com')

    def test_registro_rechaza_confirmacion_distinta(self):
        response = self.client.post(
            reverse('crear_usuario'),
            self.datos_registro(password_confirm='OtraClave123'),
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='negocio1').exists())

    def test_registro_rechaza_password_debil(self):
        response = self.client.post(
            reverse('crear_usuario'),
            self.datos_registro(password='1', password_confirm='1'),
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='negocio1').exists())

    @patch('core.views.ClienteRegistroForm.save', side_effect=IntegrityError('duplicado'))
    def test_registro_es_atomico_si_falla_guardar_cliente(self, _mock_save):
        response = self.client.post(reverse('crear_usuario'), self.datos_registro())

        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='negocio1').exists())


class SociosTests(BaseDatosMixin, TestCase):
    def test_mismo_dni_y_email_permitidos_en_distintos_locales(self):
        otro_usuario = User.objects.create_user(username='negocio2', password='ClaveSegura123')
        otro_cliente = Clientes.objects.create(
            usuario=otro_usuario,
            dni_cliente=30222333,
            nombre_local_cliente='Heladeria Dos',
            email_cliente='local2@example.com',
            celular_cliente='3333333333',
        )

        self.crear_socio(dni_socio=40111222, email_socio='ana@example.com')
        Socios.objects.create(
            id_cliente=otro_cliente,
            dni_socio=40111222,
            nombre_socio='Ana',
            apellido_socio='Gomez',
            email_socio='ana@example.com',
            celular_socio='4444444444',
        )

        self.assertEqual(Socios.objects.filter(dni_socio=40111222).count(), 2)

    def test_dni_y_email_unicos_por_local(self):
        self.crear_socio(dni_socio=40111222, email_socio='ana@example.com')

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                self.crear_socio(dni_socio=40111222, email_socio='otra@example.com')

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                self.crear_socio(dni_socio=40999888, email_socio='ana@example.com')


class PuntosTests(BaseDatosMixin, TestCase):
    def setUp(self):
        self.client.force_login(self.usuario)
        self.campania = self.crear_campania()
        self.socio = self.crear_socio(puntos=Decimal('10.00'))

    def test_canje_con_decimales_se_guarda_con_precision(self):
        response = self.client.post(
            reverse('canje', args=[self.socio.id]),
            {'monto_compra': '0.5'},
        )

        self.assertRedirects(response, f'/canjear_puntos/?buscar={self.socio.dni_socio}')
        self.socio.refresh_from_db()
        self.assertEqual(self.socio.puntos, Decimal('9.50'))
        canje = Canjes.objects.get()
        self.assertEqual(canje.puntos_canjeados, Decimal('0.50'))
        self.assertEqual(Decimal(str(canje.dinero_descuento)).quantize(Decimal('0.01')), Decimal('0.50'))

    def test_sumatoria_guarda_puntos_decimales(self):
        response = self.client.post(
            reverse('sumatoria', args=[self.socio.id]),
            {'monto_compra': '150'},
        )

        self.assertRedirects(response, f'/sumar_puntos/?buscar={self.socio.dni_socio}')
        self.socio.refresh_from_db()
        self.assertEqual(self.socio.puntos, Decimal('11.50'))
        transaccion = Transacciones.objects.get()
        self.assertEqual(transaccion.puntos_sumados, Decimal('1.50'))

    def test_montos_invalidos_no_generan_errores_500(self):
        for monto in ['abc', '', 'NaN', '-10', '0']:
            with self.subTest(monto=monto):
                respuesta_suma = self.client.post(
                    reverse('sumatoria', args=[self.socio.id]),
                    {'monto_compra': monto},
                )
                respuesta_canje = self.client.post(
                    reverse('canje', args=[self.socio.id]),
                    {'monto_compra': monto},
                )
                self.assertRedirects(respuesta_suma, f'/sumar_puntos/?buscar={self.socio.dni_socio}')
                self.assertRedirects(respuesta_canje, f'/canjear_puntos/?buscar={self.socio.dni_socio}')

        self.socio.refresh_from_db()
        self.assertEqual(self.socio.puntos, Decimal('10.00'))
        self.assertFalse(Transacciones.objects.exists())
        self.assertFalse(Canjes.objects.exists())

    def test_no_hay_errores_500_sin_campania_activa(self):
        self.campania.activa = False
        self.campania.save(update_fields=['activa'])

        respuesta_suma = self.client.post(
            reverse('sumatoria', args=[self.socio.id]),
            {'monto_compra': '100'},
        )
        respuesta_canje = self.client.post(
            reverse('canje', args=[self.socio.id]),
            {'monto_compra': '1'},
        )

        self.assertRedirects(respuesta_suma, reverse('sumar_puntos'))
        self.assertRedirects(respuesta_canje, reverse('canjear_puntos'))
        self.socio.refresh_from_db()
        self.assertEqual(self.socio.puntos, Decimal('10.00'))
        self.assertFalse(Transacciones.objects.exists())
        self.assertFalse(Canjes.objects.exists())

    def test_canje_no_permite_saldo_negativo(self):
        response = self.client.post(
            reverse('canje', args=[self.socio.id]),
            {'monto_compra': '10.01'},
        )

        self.assertRedirects(response, f'/canjear_puntos/?buscar={self.socio.dni_socio}')
        self.socio.refresh_from_db()
        self.assertEqual(self.socio.puntos, Decimal('10.00'))
        self.assertFalse(Canjes.objects.exists())

    def test_busqueda_canje_usa_coincidencia_exacta_de_codigo(self):
        socio1 = self.crear_socio(
            dni_socio=41111222,
            email_socio='s1@example.com',
            codigo_socio='ABC123',
            puntos=Decimal('10.00'),
        )
        socio2 = self.crear_socio(
            dni_socio=42222333,
            email_socio='s2@example.com',
            codigo_socio='ABC124',
            puntos=Decimal('20.00'),
        )

        response_parcial = self.client.get(reverse('canjear_puntos'), {'buscar': 'ABC1'})
        self.assertNotIn('socio_seleccionado', response_parcial.context)

        response_exacta = self.client.get(reverse('canjear_puntos'), {'buscar': 'ABC124'})
        socios = list(response_exacta.context['socio_seleccionado'])
        self.assertEqual([s.id for s in socios], [socio2.id])
        self.assertEqual(response_exacta.context['total_descuento'], Decimal('20.00'))

        response_dni = self.client.get(reverse('canjear_puntos'), {'buscar': str(socio1.dni_socio)})
        socios_dni = list(response_dni.context['socio_seleccionado'])
        self.assertEqual([s.id for s in socios_dni], [socio1.id])


class ConsultaPublicaTests(BaseDatosMixin, TestCase):
    def setUp(self):
        cache.clear()
        self.socio = self.crear_socio(codigo_socio='PUB123', puntos=Decimal('5.00'))

    def test_consulta_limita_intentos_por_ip(self):
        for _ in range(10):
            response = self.client.post(reverse('consulta_socio'), {'dato_busqueda': '99999999'})
            self.assertEqual(response.status_code, 200)

        response = self.client.post(reverse('consulta_socio'), {'dato_busqueda': '99999999'})
        self.assertEqual(response.status_code, 429)

    def test_consulta_con_texto_no_numerico_no_falla(self):
        response = self.client.post(reverse('consulta_socio'), {'dato_busqueda': 'no-es-dni'})
        self.assertEqual(response.status_code, 200)

    def test_consulta_encuentra_por_codigo(self):
        response = self.client.post(reverse('consulta_socio'), {'dato_busqueda': 'PUB123'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['socio'].id, self.socio.id)


class ReportesTests(BaseDatosMixin, TestCase):
    def test_reportes_usan_orm_y_conservan_columnas(self):
        socio = self.crear_socio(puntos=Decimal('3.00'))
        campania = self.crear_campania()
        Transacciones.objects.create(
            dni_socio=socio,
            total_compra=300,
            puntos_sumados=Decimal('3.00'),
            id_cliente=self.cliente,
            nombre_campania=campania,
        )
        Canjes.objects.create(
            dni_socio=socio,
            puntos_canjeados=Decimal('1.00'),
            dinero_descuento=1.0,
            id_cliente=self.cliente,
            nombre_campania=campania,
        )

        socios = consulta_reporte_socios(self.cliente.id)
        self.assertEqual(
            list(socios.columns),
            ['Apellido', 'Nombre', 'Email', 'Celular', 'Fecha de Alta', 'Estado Activo', 'Puntos Actuales', 'Código Socio'],
        )
        self.assertEqual(len(socios), 1)

        puntos = consulta_historico_puntos(self.cliente.id)
        self.assertEqual(
            list(puntos.columns),
            ['Nombre', 'Apellido', 'DNI', 'Monto Compra ($)', 'Puntos Ganados', 'Fecha/Hora', 'Campaña'],
        )
        self.assertEqual(len(puntos), 1)

        canjes = consulta_historico_canjes(self.cliente.id)
        self.assertEqual(
            list(canjes.columns),
            [
                'nombre_socio',
                'apellido_socio',
                'dni_socio',
                'email_socio',
                'celular_socio',
                'puntos_canjeados',
                'dinero_descuento',
                'fecha_transaccion',
                'nombre_campania',
            ],
        )
        self.assertEqual(len(canjes), 1)

    def test_exportaciones_excel_funcionan(self):
        self.crear_socio()
        self.crear_campania()
        self.client.force_login(self.usuario)

        for url in [
            reverse('ver_socios') + '?descargar=excel',
            reverse('ver_historico_puntos') + '?descargar=excel',
            reverse('ver_historico_canjes') + '?descargar=excel',
        ]:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(
                    response['Content-Type'],
                    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                )
                self.assertTrue(response.content.startswith(b'PK'))
