import streamlit as st
import pandas as pd
from conexion import get_connection_pool

def empleados(pool):
    if pool is None: return pd.DataFrame()
    
    query = "SELECT id_empleado, Nombre, Apellido, Cargo FROM Empleado ORDER BY Apellido;"
    
    try:
        conn = pool.get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query)
        results = cursor.fetchall()
        df = pd.DataFrame(results)
        df.columns = ['ID', 'Nombre', 'Apellido', 'Cargo']
        return df
    except Exception as e:
        st.error(f"Error al consultar los empleados: {e}")
        return pd.DataFrame()
    finally:
        if 'cursor' in locals() and cursor: cursor.close()
        if 'conn' in locals() and conn: conn.close()

def añadir_empleado(pool, nombre, apellido, cargo):
    if pool is None: return False
    
    if not nombre or not apellido:
        st.error("Los campos Nombre y Apellido son obligatorios.")
        return False
        
    query = "INSERT INTO Empleado (Nombre, Apellido, Cargo) VALUES (%s, %s, %s)"
    data = (nombre, apellido, cargo if cargo else None)
    
    try:
        conn = pool.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, data)
        conn.commit()
        return True
    except Exception as e:
        st.error(f"Error al añadir el empleado: {e}")
        conn.rollback()
        return False
    finally:
        if 'cursor' in locals() and cursor: cursor.close()
        if 'conn' in locals() and conn: conn.close()

def actualizar_empleado(pool, id_empleado, nombre, apellido, cargo):
    """
    Actualiza un empleado existente en la base de datos.
    """
    if pool is None: return False, "Error de conexión"

    query = """
        UPDATE Empleado
        SET 
            Nombre = %s,
            Apellido = %s,
            Cargo = %s
        WHERE 
            id_empleado = %s
    """
    data = (nombre, apellido, cargo, id_empleado)
    
    conn = None
    cursor = None
    try:
        conn = pool.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, data)
        conn.commit()
        return True, "¡Empleado actualizado con éxito!"
    except Exception as e:
        if conn: conn.rollback()
        return False, f"Error al actualizar el empleado: {e}"
    finally:
        if cursor: cursor.close()
        if conn: conn.close()