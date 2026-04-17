from config_db import db

def insertar_datos():
    print("Insertando datos de prueba...")
    
    # Insertar productos
    productos = [
        ('Carne de res', 100, 10, 'kg', 25000),
        ('Pollo', 100, 10, 'kg', 18000),
        ('Arroz', 200, 20, 'kg', 5000),
        ('Frijol', 150, 15, 'kg', 6000),
        ('Tomate', 80, 10, 'kg', 3000),
        ('Cebolla', 80, 10, 'kg', 2500),
        ('Huevos', 300, 50, 'unidades', 800),
        ('Leche', 100, 20, 'litros', 4000),
        ('Queso', 50, 10, 'kg', 15000),
        ('Aceite', 40, 5, 'litros', 12000)
    ]
    
    for prod in productos:
        try:
            query = "INSERT INTO productos (nombre, stock, stock_minimo, unidad, precio_compra) VALUES (%s, %s, %s, %s, %s)"
            db.execute_query(query, prod)
            print(f"  Producto insertado: {prod[0]}")
        except Exception as e:
            print(f"  Error con {prod[0]}: {e}")
    
    # Insertar platos
    platos = [
        ('Bandeja Paisa', 'Arroz, frijol, carne, chicharrón, huevo, aguacate', 25000, 'Principal', 1),
        ('Pechuga a la plancha', 'Pechuga de pollo con ensalada y arroz', 22000, 'Principal', 1),
        ('Huevos pericos', 'Huevos revueltos con cebolla y tomate', 12000, 'Desayuno', 1),
        ('Caldo de costilla', 'Caldo tradicional con costilla de res', 15000, 'Entrada', 1),
        ('Jugo natural', 'Jugo de frutas natural', 5000, 'Bebida', 1),
        ('Gaseosa', 'Gaseosa 350ml', 4000, 'Bebida', 1),
        ('Postre de tres leches', 'Pastel de tres leches', 8000, 'Postre', 1)
    ]
    
    for plato in platos:
        try:
            query = "INSERT INTO platos (nombre, descripcion, precio, categoria, disponible) VALUES (%s, %s, %s, %s, %s)"
            db.execute_query(query, plato)
            print(f"  Plato insertado: {plato[0]}")
        except Exception as e:
            print(f"  Error con {plato[0]}: {e}")
    
    print("\n✅ Datos insertados correctamente!")

if __name__ == "__main__":
    insertar_datos()