from config_db import db

def cargar_datos():
    print("=" * 50)
    print("CARGANDO DATOS DE PRUEBA PARA RESTO SOFT WR")
    print("=" * 50)
    
    # 1. Verificar productos
    print("\n1. Verificando productos...")
    productos = db.execute_query("SELECT COUNT(*) as total FROM productos", fetch=True)
    if productos[0]['total'] == 0:
        print("   Insertando productos...")
        productos_data = [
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
        for p in productos_data:
            try:
                db.execute_query("INSERT INTO productos (nombre, stock, stock_minimo, unidad, precio_compra) VALUES (%s, %s, %s, %s, %s)", p)
                print(f"     ✓ {p[0]}")
            except Exception as e:
                print(f"     ✗ Error con {p[0]}: {e}")
    else:
        print(f"   ✓ Ya existen {productos[0]['total']} productos")
    
    # 2. Verificar platos
    print("\n2. Verificando platos del menú...")
    platos = db.execute_query("SELECT COUNT(*) as total FROM platos", fetch=True)
    if platos[0]['total'] == 0:
        print("   Insertando platos...")
        platos_data = [
            ('Bandeja Paisa', 'Arroz, frijol, carne, chicharrón, huevo, aguacate', 28000, 'Principal', 1),
            ('Pechuga a la plancha', 'Pechuga de pollo con ensalada y arroz', 22000, 'Principal', 1),
            ('Huevos pericos', 'Huevos revueltos con cebolla y tomate', 15000, 'Desayuno', 1),
            ('Caldo de costilla', 'Caldo tradicional con costilla de res', 18000, 'Entrada', 1),
            ('Sándwich mixto', 'Pan, jamón, queso, lechuga, tomate', 16000, 'Rápido', 1),
            ('Jugo natural', 'Jugo de frutas natural', 6000, 'Bebida', 1),
            ('Gaseosa', 'Gaseosa 350ml', 4500, 'Bebida', 1),
            ('Postre de tres leches', 'Pastel de tres leches', 10000, 'Postre', 1),
            ('Tiramisú', 'Postre italiano con café', 12000, 'Postre', 1),
            ('Sopa de verduras', 'Sopa de verduras frescas', 14000, 'Entrada', 1)
        ]
        for p in platos_data:
            try:
                db.execute_query("INSERT INTO platos (nombre, descripcion, precio, categoria, disponible) VALUES (%s, %s, %s, %s, %s)", p)
                print(f"     ✓ {p[0]}")
            except Exception as e:
                print(f"     ✗ Error con {p[0]}: {e}")
    else:
        print(f"   ✓ Ya existen {platos[0]['total']} platos")
    
    # 3. Verificar mesas
    print("\n3. Verificando mesas...")
    mesas = db.execute_query("SELECT COUNT(*) as total FROM mesas", fetch=True)
    if mesas[0]['total'] == 0:
        print("   Insertando mesas...")
        for i in range(1, 11):
            try:
                db.execute_query("INSERT INTO mesas (numero_mesa, capacidad, ubicacion, estado) VALUES (%s, %s, %s, %s)", (i, 4, 'Salón Principal', 'disponible'))
                print(f"     ✓ Mesa {i}")
            except Exception as e:
                print(f"     ✗ Error con mesa {i}: {e}")
    else:
        print(f"   ✓ Ya existen {mesas[0]['total']} mesas")
    
    # 4. Verificar clientes
    print("\n4. Verificando clientes...")
    clientes = db.execute_query("SELECT COUNT(*) as total FROM clientes", fetch=True)
    if clientes[0]['total'] == 0:
        print("   Insertando clientes...")
        clientes_data = [
            ('Carlos Rodríguez', '12345678', '3001112233', 'carlos@email.com', 150),
            ('Ana Martínez', '87654321', '3104445566', 'ana@email.com', 320),
            ('Luis Fernández', '11223344', '3207778899', 'luis@email.com', 75),
            ('María González', '44332211', '3051234567', 'maria@email.com', 500)
        ]
        for c in clientes_data:
            try:
                db.execute_query("INSERT INTO clientes (nombre, documento, telefono, email, puntos) VALUES (%s, %s, %s, %s, %s)", c)
                print(f"     ✓ {c[0]}")
            except Exception as e:
                print(f"     ✗ Error con {c[0]}: {e}")
    else:
        print(f"   ✓ Ya existen {clientes[0]['total']} clientes")
    
    # 5. Resumen final
    print("\n" + "=" * 50)
    print("RESUMEN FINAL:")
    print("=" * 50)
    
    total_productos = db.execute_query("SELECT COUNT(*) as total FROM productos", fetch=True)[0]['total']
    total_platos = db.execute_query("SELECT COUNT(*) as total FROM platos", fetch=True)[0]['total']
    total_mesas = db.execute_query("SELECT COUNT(*) as total FROM mesas", fetch=True)[0]['total']
    total_clientes = db.execute_query("SELECT COUNT(*) as total FROM clientes", fetch=True)[0]['total']
    
    print(f"📦 Productos: {total_productos}")
    print(f"🍽️ Platos: {total_platos}")
    print(f"🪑 Mesas: {total_mesas}")
    print(f"👤 Clientes: {total_clientes}")
    
    if total_platos > 0:
        print("\n✅ ¡DATOS CARGADOS CORRECTAMENTE!")
        print("   Ahora puedes usar la pantalla de VENTAS")
    else:
        print("\n⚠️ ERROR: No se pudieron cargar los platos")
        print("   Verifica la conexión a la base de datos")
    
    print("\nPresiona Enter para salir...")
    input()

if __name__ == "__main__":
    cargar_datos()