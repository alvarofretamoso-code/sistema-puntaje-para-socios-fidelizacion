import pandas as pd


def _dataframe(filas, campos, columnas):
    df = pd.DataFrame(list(filas))
    if df.empty:
        return pd.DataFrame(columns=columnas)
    df = df.rename(columns=dict(zip(campos, columnas)))[columnas]
    for columna in df.columns:
        if isinstance(df[columna].dtype, pd.DatetimeTZDtype):
            df[columna] = df[columna].dt.tz_localize(None)
    return df


def consulta_historico_canjes(id_cliente_id):
    from core.models import Canjes

    campos = [
        'dni_socio__nombre_socio',
        'dni_socio__apellido_socio',
        'dni_socio__dni_socio',
        'dni_socio__email_socio',
        'dni_socio__celular_socio',
        'puntos_canjeados',
        'dinero_descuento',
        'fecha_transaccion',
        'nombre_campania__nombre_campania',
    ]
    columnas = [
        'nombre_socio',
        'apellido_socio',
        'dni_socio',
        'email_socio',
        'celular_socio',
        'puntos_canjeados',
        'dinero_descuento',
        'fecha_transaccion',
        'nombre_campania',
    ]
    filas = (
        Canjes.objects.filter(id_cliente_id=id_cliente_id)
        .order_by('-fecha_transaccion')
        .values(*campos)
    )
    return _dataframe(filas, campos, columnas)


def consulta_historico_puntos(id_cliente_id):
    from core.models import Transacciones

    campos = [
        'dni_socio__nombre_socio',
        'dni_socio__apellido_socio',
        'dni_socio__dni_socio',
        'total_compra',
        'puntos_sumados',
        'fecha_transaccion',
        'nombre_campania__nombre_campania',
    ]
    columnas = [
        'Nombre',
        'Apellido',
        'DNI',
        'Monto Compra ($)',
        'Puntos Ganados',
        'Fecha/Hora',
        'Campaña',
    ]
    filas = (
        Transacciones.objects.filter(id_cliente_id=id_cliente_id)
        .order_by('-fecha_transaccion')
        .values(*campos)
    )
    return _dataframe(filas, campos, columnas)


def consulta_reporte_socios(id_cliente_id):
    from core.models import Socios

    campos = [
        'apellido_socio',
        'nombre_socio',
        'email_socio',
        'celular_socio',
        'fecha_alta',
        'activo',
        'puntos',
        'codigo_socio',
    ]
    columnas = [
        'Apellido',
        'Nombre',
        'Email',
        'Celular',
        'Fecha de Alta',
        'Estado Activo',
        'Puntos Actuales',
        'Código Socio',
    ]
    filas = (
        Socios.objects.filter(id_cliente_id=id_cliente_id, eliminado=False)
        .order_by('apellido_socio')
        .values(*campos)
    )
    return _dataframe(filas, campos, columnas)
