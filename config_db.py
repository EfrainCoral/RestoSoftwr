import mysql.connector
from mysql.connector import Error

class Database:
    def __init__(self):
        self.connection = None
    
    def connect(self):
        try:
            self.connection = mysql.connector.connect(
                host="localhost",
                user="root",
                password="",  # Cambia si tienes contraseña
                database="restosoft_db"
            )
            return self.connection
        except Error as e:
            print(f"Error de conexión: {e}")
            return None
    
    def execute_query(self, query, params=None, fetch=False):
        conn = self.connect()
        if not conn:
            return None if not fetch else []
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(query, params or ())
            if fetch:
                result = cursor.fetchall()
                return result
            else:
                conn.commit()
                return cursor.lastrowid
        except Error as e:
            conn.rollback()
            print(f"Error en consulta: {e}")
            raise e
        finally:
            cursor.close()
            conn.close()

db = Database()