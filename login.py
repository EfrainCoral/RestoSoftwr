import tkinter as tk
from tkinter import messagebox, ttk
from config_db import db

class LoginApp:
    def __init__(self, root):
        self.root = root
        self.root.title("RestoSoftWR - Sistema de Gestión de Restaurantes")
        self.root.geometry("1000x600")
        self.root.resizable(False, False)
        
        self.center_window()
        
        # Colores
        self.colors = {
            'primary': '#1a252f',
            'success': '#27ae60',
            'white': '#ffffff',
            'gray': '#95a5a6',
            'light': '#ecf0f1',
            'dark': '#2c3e50',
            'gold': '#f39c12'
        }
        
        # Frame principal
        main_frame = tk.Frame(self.root, bg=self.colors['primary'])
        main_frame.pack(fill='both', expand=True)
        
        # Panel izquierdo
        left_panel = tk.Frame(main_frame, bg=self.colors['primary'], width=500)
        left_panel.pack(side='left', fill='both', expand=True)
        left_panel.pack_propagate(False)
        self.setup_left_panel(left_panel)
        
        # Panel derecho
        right_panel = tk.Frame(main_frame, bg=self.colors['white'], width=500)
        right_panel.pack(side='right', fill='both', expand=True)
        right_panel.pack_propagate(False)
        self.setup_right_panel(right_panel)
        
        self.username_entry.focus()
    
    def center_window(self):
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (1000 // 2)
        y = (self.root.winfo_screenheight() // 2) - (600 // 2)
        self.root.geometry(f'1000x600+{x}+{y}')
    
    def setup_left_panel(self, parent):
        center_frame = tk.Frame(parent, bg=self.colors['primary'])
        center_frame.place(relx=0.5, rely=0.5, anchor='center')
        
        tk.Label(center_frame, text="🍽️", font=("Segoe UI", 72), 
                bg=self.colors['primary'], fg=self.colors['gold']).pack(pady=(0, 20))
        tk.Label(center_frame, text="RESTO SOFT WR", font=("Segoe UI", 36, "bold"), 
                bg=self.colors['primary'], fg=self.colors['white']).pack()
        tk.Label(center_frame, text="Sistema Profesional de Gestión de Restaurantes", 
                font=("Segoe UI", 12), bg=self.colors['primary'], fg=self.colors['light']).pack(pady=(10, 40))
        
        features = [
            ("📊", "Gestión de inventario"),
            ("💰", "Control de ventas"),
            ("📈", "Reportes financieros"),
            ("👥", "Administración de empleados"),
            ("🪑", "Gestión de mesas"),
            ("⭐", "Programa de fidelización")
        ]
        
        for icon, text in features:
            frame = tk.Frame(center_frame, bg=self.colors['primary'])
            frame.pack(anchor='w', pady=5)
            tk.Label(frame, text=icon, font=("Segoe UI", 14), 
                    bg=self.colors['primary'], fg=self.colors['gold']).pack(side='left')
            tk.Label(frame, text=text, font=("Segoe UI", 10), 
                    bg=self.colors['primary'], fg=self.colors['light']).pack(side='left', padx=(10, 0))
    
    def setup_right_panel(self, parent):
        form_frame = tk.Frame(parent, bg=self.colors['white'])
        form_frame.place(relx=0.5, rely=0.5, anchor='center')
        
        tk.Label(form_frame, text="Bienvenido", font=("Segoe UI", 28, "bold"), 
                bg=self.colors['white'], fg=self.colors['dark']).pack(pady=(0, 5))
        tk.Label(form_frame, text="Ingrese sus credenciales para continuar", 
                font=("Segoe UI", 11), bg=self.colors['white'], fg=self.colors['gray']).pack(pady=(0, 35))
        
        # Usuario
        user_frame = tk.Frame(form_frame, bg=self.colors['white'])
        user_frame.pack(fill='x', pady=10)
        tk.Label(user_frame, text="👤", font=("Segoe UI", 16), 
                bg=self.colors['white'], fg=self.colors['gray']).pack(side='left', padx=(0, 12))
        user_entry_frame = tk.Frame(user_frame, bg=self.colors['white'], relief='solid', bd=1)
        user_entry_frame.pack(side='left', fill='x', expand=True)
        self.username_entry = tk.Entry(user_entry_frame, font=("Segoe UI", 12), 
                                       bg=self.colors['white'], fg=self.colors['dark'], relief='flat', width=28)
        self.username_entry.pack(fill='x', padx=12, pady=12)
        self.username_entry.bind('<Return>', lambda e: self.password_entry.focus())
        
        # Contraseña
        pass_frame = tk.Frame(form_frame, bg=self.colors['white'])
        pass_frame.pack(fill='x', pady=10)
        tk.Label(pass_frame, text="🔒", font=("Segoe UI", 16), 
                bg=self.colors['white'], fg=self.colors['gray']).pack(side='left', padx=(0, 12))
        pass_entry_frame = tk.Frame(pass_frame, bg=self.colors['white'], relief='solid', bd=1)
        pass_entry_frame.pack(side='left', fill='x', expand=True)
        self.password_entry = tk.Entry(pass_entry_frame, font=("Segoe UI", 12), 
                                       bg=self.colors['white'], fg=self.colors['dark'], relief='flat', width=28, show="•")
        self.password_entry.pack(fill='x', padx=12, pady=12)
        self.password_entry.bind('<Return>', lambda e: self.login())
        
        # Botón
        login_btn = tk.Button(form_frame, text="INICIAR SESIÓN", command=self.login,
                              font=("Segoe UI", 13, "bold"), bg=self.colors['success'], 
                              fg=self.colors['white'], activebackground='#219a52', cursor='hand2', 
                              relief='flat', width=28, height=1)
        login_btn.pack(pady=(30, 20), ipady=10)
        
        def on_enter(e): login_btn['bg'] = '#219a52'
        def on_leave(e): login_btn['bg'] = self.colors['success']
        login_btn.bind('<Enter>', on_enter)
        login_btn.bind('<Leave>', on_leave)
        
        tk.Label(form_frame, text="¿Olvidó su contraseña? Contacte al administrador", 
                font=("Segoe UI", 9), bg=self.colors['white'], fg=self.colors['gray'], cursor='hand2').pack()
        
        tk.Label(parent, text="Versión 2.0", font=("Segoe UI", 9), 
                bg=self.colors['white'], fg=self.colors['gray']).place(relx=0.95, rely=0.95, anchor='se')
    
    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showerror("Error", "❌ Complete todos los campos")
            return
        
        self.root.config(cursor="watch")
        self.root.update()
        
        try:
            user = db.execute_query("SELECT id, username, rol FROM usuarios WHERE username = %s AND password = %s", 
                                   (username, password), fetch=True)
            if user:
                self.root.destroy()
                root_main = tk.Tk()
                from main_app import MainApp
                MainApp(root_main, user[0])
                root_main.mainloop()
            else:
                messagebox.showerror("Error", "❌ Usuario o contraseña incorrectos")
                self.password_entry.delete(0, tk.END)
                self.username_entry.focus()
        except Exception as e:
            messagebox.showerror("Error", f"❌ Error de conexión: {str(e)}")
        finally:
            self.root.config(cursor="")


if __name__ == "__main__":
    root = tk.Tk()
    app = LoginApp(root)
    root.mainloop()