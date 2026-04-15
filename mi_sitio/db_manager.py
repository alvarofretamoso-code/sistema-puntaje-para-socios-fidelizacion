import sqlite3
import pandas as pd



def consulta_historico_canjes(id_cliente_id):
    with sqlite3.connect("db.sqlite3") as conexion:
        
        consulta = """
            SELECT 
                s.nombre_socio, 
                s.apellido_socio, 
                s.dni_socio,
                s.email_socio, 
                s.celular_socio,
                c.puntos_canjeados, 
                c.dinero_descuento, 
                c.fecha_transaccion,
                cam.nombre_campania
            FROM core_canjes c
            INNER JOIN core_socios s ON c.dni_socio_id = s.id
            INNER JOIN core_campanias cam ON c.nombre_campania_id = cam.id
            WHERE c.id_cliente_id = ?
            ORDER BY c.fecha_transaccion DESC
        """
        
        dataframe_tabla = pd.read_sql_query(
            consulta, 
            conexion, 
            params=(id_cliente_id,)
        )
        
    return dataframe_tabla


def consulta_historico_puntos(id_cliente_id):
    with sqlite3.connect("db.sqlite3") as conexion:
        
        consulta = """
            SELECT 
                s.nombre_socio AS 'Nombre', 
                s.apellido_socio AS 'Apellido', 
                s.dni_socio AS 'DNI',
                t.total_compra AS 'Monto Compra ($)', 
                t.puntos_sumados AS 'Puntos Ganados', 
                t.fecha_transaccion AS 'Fecha/Hora',
                cam.nombre_campania AS 'Campaña'
            FROM core_transacciones t
            INNER JOIN core_socios s ON t.dni_socio_id = s.id
            INNER JOIN core_campanias cam ON t.nombre_campania_id = cam.id
            WHERE t.id_cliente_id = ?
            ORDER BY t.fecha_transaccion DESC
        """
        
        dataframe_tabla = pd.read_sql_query(
            consulta, 
            conexion, 
            params=(id_cliente_id,)
        )
        
    return dataframe_tabla

def consulta_reporte_socios(id_cliente_id):
    with sqlite3.connect("db.sqlite3") as conexion:
        
        consulta = """
            SELECT 
                apellido_socio AS 'Apellido',
                nombre_socio AS 'Nombre', 
                email_socio AS 'Email', 
                celular_socio AS 'Celular', 
                fecha_alta AS 'Fecha de Alta', 
                activo AS 'Estado Activo', 
                puntos AS 'Puntos Actuales', 
                codigo_socio AS 'Código Socio'
            FROM core_socios
            WHERE id_cliente_id = ? AND eliminado = 0
            ORDER BY apellido_socio ASC
        """
        
        dataframe_tabla = pd.read_sql_query(
            consulta, 
            conexion, 
            params=(id_cliente_id,)
        )
        
    return dataframe_tabla