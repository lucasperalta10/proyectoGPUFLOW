import streamlit as st
import mysql.connector
from mysql.connector import pooling

#conexion a la base de datos

@st.cache_resource
def get_connection_pool():
    try:
        DB_USER = "root"
        DB_PASS = "SADASvfsbgd214677568savdsDSA_,v-.,a.d_SAA"
        DB_HOST = "localhost"
        DB_NAME = "db_almacenrtx"
        
        pool = pooling.MySQLConnectionPool(
            pool_name="streamlit_pool",
            pool_size=5,
            user=DB_USER,
            password=DB_PASS,
            host=DB_HOST,
            database=DB_NAME
        )
        
        return pool
    
    except Exception as e:
        print(f"Error al crear el pool de MySQL: {e}")
        st.error(f"Error de conexión a la base de datos: {e}")
        return None