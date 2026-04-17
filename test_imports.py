print("Verificando imports...")

try:
    print("1. Importando config_db...")
    from config_db import db
    print("   OK")
except Exception as e:
    print(f"   ERROR: {e}")

try:
    print("2. Importando login...")
    from login import LoginApp
    print("   OK")
except Exception as e:
    print(f"   ERROR: {e}")

try:
    print("3. Importando main_app...")
    from main_app import MainApp
    print("   OK")
except Exception as e:
    print(f"   ERROR: {e}")

try:
    print("4. Importando empleados...")
    from empleados import EmpleadosFrame
    print("   OK")
except Exception as e:
    print(f"   ERROR: {e}")

try:
    print("5. Importando clientes...")
    from clientes import ClientesFrame
    print("   OK")
except Exception as e:
    print(f"   ERROR: {e}")

try:
    print("6. Importando mesas...")
    from mesas import MesasFrame
    print("   OK")
except Exception as e:
    print(f"   ERROR: {e}")

try:
    print("7. Importando proveedores...")
    from proveedores import ProveedoresFrame
    print("   OK")
except Exception as e:
    print(f"   ERROR: {e}")

try:
    print("8. Importando menu...")
    from menu import MenuFrame
    print("   OK")
except Exception as e:
    print(f"   ERROR: {e}")

try:
    print("9. Importando ventas...")
    from ventas import VentasFrame
    print("   OK")
except Exception as e:
    print(f"   ERROR: {e}")

try:
    print("10. Importando reportes...")
    from reportes import ReportesFrame
    print("   OK")
except Exception as e:
    print(f"   ERROR: {e}")

print("\n✅ Verificación completada")