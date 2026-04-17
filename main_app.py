import tkinter as tk
from tkinter import ttk, messagebox

# Importaciones después de la clase para evitar circularidad
class MainApp:
    def __init__(self, root, user_data):
        self.root = root
        self.user_id = user_data['id']
        self.username = user_data['username']
        self.rol = user_data['rol']
        
        self.root.title(f"RestoSoftWR - {self.username}")
        self.root.geometry("1200x700")
        self.root.state('zoomed')
        
        # Configurar estilo
        self.setup_styles()
        
        # Crear barra de menú
        self.create_menubar()
        
        # Crear notebook (pestañas)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Inicializar frames (importación tardía)
        self.init_frames()
        
        # Barra de estado
        self.status_bar = tk.Label(self.root, text="Listo", bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Cargar datos iniciales
        self.update_status(f"Sistema listo. Bienvenido {self.username}!")
    
    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configurar colores
        style.configure('TNotebook', background='#ecf0f1')
        style.configure('TNotebook.Tab', padding=[10, 5], font=('Arial', 10))
        style.map('TNotebook.Tab', background=[('selected', '#3498db'), ('active', '#2980b9')])
        
        style.configure('Treeview', rowheight=25, font=('Arial', 9))
        style.configure('Treeview.Heading', font=('Arial', 10, 'bold'))
        
        style.configure('TButton', font=('Arial', 9), padding=5)
        style.map('TButton', background=[('active', '#3498db')])
    
    def create_menubar(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # Menú Archivo
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Archivo", menu=file_menu)
        file_menu.add_command(label="Cambiar usuario", command=self.logout)
        file_menu.add_separator()
        file_menu.add_command(label="Salir", command=self.root.quit)
        
        # Menú Ayuda
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Ayuda", menu=help_menu)
        help_menu.add_command(label="Manual de usuario", command=self.show_help)
        help_menu.add_command(label="Acerca de", command=self.show_about)
    
    def init_frames(self):
        # Importaciones dentro del método para evitar circularidad
        from empleados import EmpleadosFrame
        from mesas import MesasFrame
        from clientes import ClientesFrame
        from proveedores import ProveedoresFrame
        from menu import MenuFrame
        from ventas import VentasFrame
        from reportes import ReportesFrame
        from acerca_de import AcercaDeFrame
        
        # Solo admin puede ver módulos de administración
        if self.rol == 'admin':
            self.empleados_frame = EmpleadosFrame(self.notebook)
            self.mesas_frame = MesasFrame(self.notebook)
            self.clientes_frame = ClientesFrame(self.notebook)
            self.proveedores_frame = ProveedoresFrame(self.notebook)
            self.menu_frame = MenuFrame(self.notebook, readonly=False)
            
            self.notebook.add(self.empleados_frame, text="👥 Empleados")
            self.notebook.add(self.mesas_frame, text="🪑 Mesas")
            self.notebook.add(self.clientes_frame, text="👤 Clientes")
            self.notebook.add(self.proveedores_frame, text="🏢 Proveedores")
            self.notebook.add(self.menu_frame, text="🍽️ Menú")
        else:
            # Para vendedores, solo lectura en menú
            self.menu_frame = MenuFrame(self.notebook, readonly=True)
            self.notebook.add(self.menu_frame, text="🍽️ Menú")
        
        # Ventas y reportes visibles para todos
        self.ventas_frame = VentasFrame(self.notebook, self.user_id, self.username)
        self.reportes_frame = ReportesFrame(self.notebook)
        self.acerca_de_frame = AcercaDeFrame(self.notebook)
        
        self.notebook.add(self.ventas_frame, text="💰 Ventas")
        self.notebook.add(self.reportes_frame, text="📊 Reportes")
        self.notebook.add(self.acerca_de_frame, text="ℹ️ Acerca de")
        
        # Seleccionar pestaña de ventas por defecto
        self.notebook.select(self.ventas_frame)
    
    def update_status(self, message):
        self.status_bar.config(text=f" {message}")
        self.root.update_idletasks()
    
    def logout(self):
        if messagebox.askyesno("Confirmar", "¿Desea cerrar sesión?"):
            self.root.destroy()
            from login import LoginApp
            root_login = tk.Tk()
            LoginApp(root_login)
            root_login.mainloop()
    
    def show_help(self):
        messagebox.showinfo("Ayuda", 
                           "RestoSoftWR v2.0\n\n"
                           "Funcionalidades principales:\n"
                           "• Gestión de empleados\n"
                           "• Gestión de mesas\n"
                           "• Gestión de clientes\n"
                           "• Gestión de proveedores\n"
                           "• Control de inventario\n"
                           "• Administración del menú\n"
                           "• Punto de venta\n"
                           "• Facturación\n"
                           "• Reportes mensuales\n\n"
                           "Para más ayuda, consulte la documentación.\n\n"
                           "Desarrollado por: Efraín Coral\n"
                           "www.restosoftwr.com")
    
    def show_about(self):
        messagebox.showinfo("Acerca de RestoSoftWR",
                           "🍽️ RESTO SOFT WR 🍽️\n"
                           "Sistema de Gestión de Restaurantes\n"
                           "Versión 2.0\n\n"
                           "Desarrollado por: Efraín Coral\n"
                           "Dirección: Cra 5 # 13-03, Pasto-Nariño\n"
                           "Email: efrain.coral@restosoftwr.com\n"
                           "Web: www.restosoftwr.com\n\n"
                           "© 2024 - Todos los derechos reservados\n"
                           "Protegido por ley de derechos de autor")