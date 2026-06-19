import streamlit as st
import pandas as pd
from conexion import get_connection_pool



def obtener_productos(pool):
    if pool is None:
        st.warning("No hay pool de conexión.")
        return pd.DataFrame()

    query = """
    SELECT 
        p.id_producto, p.Nombre, p.Marca, p.Modelo, p.Memoria_VRAM,
        p.Precio, p.Stock, pr.Nombre AS Proveedor
    FROM Producto p
    LEFT JOIN Proveedor pr ON p.id_proveedor = pr.id_proveedor
    ORDER BY p.Marca, p.Modelo;
    """
    
    try:
        conn = pool.get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query)
        results = cursor.fetchall()
        
        df = pd.DataFrame(results)
        
        df.columns = [
            'ID', 'Nombre', 'Marca', 'Modelo', 
            'VRAM', 'Precio', 'Stock', 'Proveedor'
        ]
        return df
        
    except Exception as e:
        st.error(f"Error al consultar los productos: {e}")
        return pd.DataFrame()
    finally:
        if 'cursor' in locals() and cursor:
            cursor.close()
        if 'conn' in locals() and conn:
            conn.close()
def añadir_producto(pool, nombre, marca, modelo, vram, precio, stock, id_proveedor):
    if pool is None: return False

    query = """
        INSERT INTO Producto 
            (Nombre, Marca, Modelo, Memoria_VRAM, Precio, Stock, id_proveedor)
        VALUES 
            (%s, %s, %s, %s, %s, %s, %s)
    """
    data = (nombre, marca, modelo, vram, precio, stock, id_proveedor)
    
    try:
        conn = pool.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, data)
        conn.commit()
        return True
    except Exception as e:
        st.error(f"Error al añadir el producto: {e}")
        conn.rollback()
        return False
    finally:
        if 'cursor' in locals() and cursor: cursor.close()
        if 'conn' in locals() and conn: conn.close()

def productos_y_precios_disponibles(pool):
    if pool is None: return pd.DataFrame()
    
    query = """
    SELECT id_producto, Nombre, Marca, Modelo, Precio, Stock 
    FROM Producto 
    WHERE Stock > 0 
    ORDER BY Marca, Modelo;
    """
    try:
        conn = pool.get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query)
        results = cursor.fetchall()
        return pd.DataFrame(results)
    except Exception as e:
        st.error(f"Error al consultar productos disponibles: {e}")
        return pd.DataFrame()
    finally:
        if 'cursor' in locals() and cursor: cursor.close()
        if 'conn' in locals() and conn: conn.close()

def actualizar_producto(pool, id_producto, nombre, marca, modelo, vram, precio, stock, id_proveedor):
    """
    Actualiza un producto existente en la base de datos.
    """
    if pool is None: return False
    query = """
        UPDATE Producto
        SET 
            Nombre = %s,
            Marca = %s,
            Modelo = %s,
            Memoria_VRAM = %s,
            Precio = %s,
            Stock = %s,
            id_proveedor = %s
        WHERE 
            id_producto = %s
    """
    data = (nombre, marca, modelo, vram, precio, stock, id_proveedor, id_producto)
    try:
        conn = pool.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, data)
        conn.commit()
        return True
    except Exception as e:
        st.error(f"Error al actualizar el producto: {e}")
        conn.rollback()
        return False
    finally:
        if 'cursor' in locals() and cursor: cursor.close()
        if 'conn' in locals() and conn: conn.close()
def obtener_stock_bajo(pool, umbral=10):
    """
    Obtiene productos con stock igual o inferior a un umbral.
    """
    if pool is None: return pd.DataFrame()
    query = """
        SELECT Nombre, Marca, Modelo, Stock 
        FROM Producto 
        WHERE Stock <= %s AND Stock > 0
        ORDER BY Stock ASC;
    """
    data = (umbral,)
    try:
        conn = pool.get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, data)
        results = cursor.fetchall()
        return pd.DataFrame(results)
    except Exception as e:
        st.error(f"Error al consultar stock bajo: {e}")
        return pd.DataFrame()
    finally:
        if 'cursor' in locals() and cursor: cursor.close()
        if 'conn' in locals() and conn: conn.close()
def eliminar_producto(pool, id_producto):
    """
    Elimina un producto de la base de datos usando su ID.
    Maneja la restricción de clave externa si el producto ya fue vendido.
    """
    if pool is None: return False, "Error de conexión"
    if not id_producto: return False, "No se seleccionó un ID"
        
    query = "DELETE FROM Producto WHERE id_producto = %s"
    data = (id_producto,) 
    
    conn = None
    cursor = None
    
    try:
        conn = pool.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, data)
        

        if cursor.rowcount == 1:
            conn.commit() 
            return True, "¡Producto eliminado con éxito!"
        else:
            conn.rollback() 
            return False, "No se encontró ningún producto con ese ID."
        
    except Exception as e:
        if conn:
            conn.rollback()
        
        if "foreign key constraint" in str(e).lower():
            return False, "Error: No se puede eliminar. El producto ya está asociado a una o más ventas."
        else:
            return False, f"Error inesperado al eliminar el producto: {e}"
    finally:
        if cursor: cursor.close()
        if conn: conn.close()