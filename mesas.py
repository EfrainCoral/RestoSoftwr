import tkinter as tk
from tkinter import ttk, messagebox
from config_db import db

class MesasFrame(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.pack(fill='both', expand=True)
        self.mesa_seleccionada = None
        
        # Título
        header_frame = tk.Frame(self, bg='#3498db', height=50)
        header_frame.pack(fill='x')
        tk.Label(header_frame, text="🪑 GESTIÓN DE MESAS", 
                font=("Arial", 16, "bold"), bg='#3498db', fg='white').pack(pady=10)
        
        # Frame de formulario
        form_frame = tk.LabelFrame(self, text="Registrar Mesa", font=("Arial", 10, "bold"), padx=10, pady=10)
        form_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(form_frame, text="Número:").grid(row=0, column=0, padx=5, pady=5)
        self.numero_entry = tk.Entry(form_frame, width=10)
        self.numero_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(form_frame, text="Capacidad:").grid(row=0, column=2, padx=5, pady=5)
        self.capacidad_entry = tk.Entry(form_frame, width=10)
        self.capacidad_entry.insert(0, "4")
        self.capacidad_entry.grid(row=0, column=3, padx=5, pady=5)
        
        tk.Label(form_frame, text="Ubicación:").grid(row=1, column=0, padx=5, pady=5)
        self.ubicacion_combo = ttk.Combobox(form_frame, values=["Terraza", "Salón Principal", "Salón VIP", "Barra"], width=15)
        self.ubicacion_combo.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(form_frame, text="Estado:").grid(row=1, column=2, padx=5, pady=5)
        self.estado_combo = ttk.Combobox(form_frame, values=["disponible", "ocupada", "reservada", "mantenimiento"], width=15, state='readonly')
        self.estado_combo.set("disponible")
        self.estado_combo.grid(row=1, column=3, padx=5, pady=5)
        
        btn_frame = tk.Frame(form_frame)
        btn_frame.grid(row=2, column=0, columnspan=4, pady=10)
        tk.Button(btn_frame, text="➕ Agregar Mesa", command=self.agregar_mesa,
                 bg='#27ae60', fg='white', padx=20, cursor='hand2').pack(side='left', padx=5)
        tk.Button(btn_frame, text="🔄 Actualizar", command=self.cargar_mesas,
                 bg='#3498db', fg='white', padx=20, cursor='hand2').pack(side='left', padx=5)
        
        # Panel principal dividido
        paned = tk.PanedWindow(self, orient=tk.HORIZONTAL)
        paned.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Panel izquierdo - Mapa de mesas
        left_frame = tk.LabelFrame(paned, text="Mapa de Mesas", font=("Arial", 10, "bold"))
        paned.add(left_frame, width=600)
        
        self.canvas = tk.Canvas(left_frame, bg='#ecf0f1', height=400)
        self.canvas.pack(fill='both', expand=True)
        
        scroll_y = ttk.Scrollbar(left_frame, orient='vertical', command=self.canvas.yview)
        scroll_y.pack(side='right', fill='y')
        self.canvas.configure(yscrollcommand=scroll_y.set)
        
        self.mapa_frame = tk.Frame(self.canvas, bg='#ecf0f1')
        self.canvas_window = self.canvas.create_window((0, 0), window=self.mapa_frame, anchor='nw')
        self.mapa_frame.bind('<Configure>', self.on_frame_configure)
        self.canvas.bind('<Configure>', self.on_canvas_configure)
        
        # Panel derecho - Lista de mesas
        right_frame = tk.LabelFrame(paned, text="Lista de Mesas", font=("Arial", 10, "bold"))
        paned.add(right_frame, width=350)
        
        columns = ("ID", "N°", "Cap", "Ubicación", "Estado")
        self.tree = ttk.Treeview(right_frame, columns=columns, show='headings', height=15)
        self.tree.heading("ID", text="ID")
        self.tree.heading("N°", text="N° Mesa")
        self.tree.heading("Cap", text="Cap")
        self.tree.heading("Ubicación", text="Ubicación")
        self.tree.heading("Estado", text="Estado")
        self.tree.column("ID", width=40)
        self.tree.column("N°", width=60)
        self.tree.column("Cap", width=50)
        self.tree.column("Ubicación", width=100)
        self.tree.column("Estado", width=80)
        
        scroll = ttk.Scrollbar(right_frame, orient='vertical', command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side='left', fill='both', expand=True)
        scroll.pack(side='right', fill='y')
        
        self.tree.bind('<<TreeviewSelect>>', self.on_seleccionar)
        
        # Botones de acción
        action_frame = tk.Frame(right_frame)
        action_frame.pack(fill='x', pady=10)
        tk.Button(action_frame, text="✏️ Editar", command=self.editar_mesa,
                 bg='#f39c12', fg='white', padx=20, cursor='hand2').pack(side='left', padx=5, expand=True, fill='x')
        tk.Button(action_frame, text="🗑️ Eliminar", command=self.eliminar_mesa,
                 bg='#e74c3c', fg='white', padx=20, cursor='hand2').pack(side='left', padx=5, expand=True, fill='x')
        
        # Cargar datos
        self.cargar_mesas()
    
    def on_frame_configure(self, event):
        self.canvas.configure(scrollregion=self.canvas.bbox('all'))
    
    def on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)
    
    def cargar_mesas(self):
        # Limpiar mapa
        for widget in self.mapa_frame.winfo_children():
            widget.destroy()
        
        # Limpiar tree
        for row in self.tree.get_children():
            self.tree.delete(row)
        
        try:
            mesas = db.execute_query("SELECT * FROM mesas ORDER BY numero_mesa", fetch=True)
            
            # Estadísticas
            total = len(mesas)
            disponibles = sum(1 for m in mesas if m['estado'] == 'disponible')
            ocupadas = sum(1 for m in mesas if m['estado'] == 'ocupada')
            
            # Colores por estado
            colores = {
                'disponible': '#2ecc71',
                'ocupada': '#e74c3c',
                'reservada': '#f39c12',
                'mantenimiento': '#95a5a6'
            }
            
            # Crear mapa visual
            row, col = 0, 0
            for mesa in mesas:
                color = colores.get(mesa['estado'], '#ecf0f1')
                
                frame_mesa = tk.Frame(self.mapa_frame, bg=color, relief='raised', bd=2, width=120, height=100)
                frame_mesa.grid(row=row, column=col, padx=10, pady=10)
                frame_mesa.pack_propagate(False)
                
                tk.Label(frame_mesa, text=f"Mesa {mesa['numero_mesa']}", font=("Arial", 10, "bold"), bg=color, fg='white').pack(pady=(10, 0))
                tk.Label(frame_mesa, text=f"Cap: {mesa['capacidad']}", font=("Arial", 8), bg=color, fg='white').pack()
                tk.Label(frame_mesa, text=mesa['estado'].upper(), font=("Arial", 8, "bold"), bg=color, fg='white').pack()
                
                btn = tk.Button(frame_mesa, text="Cambiar Estado", command=lambda m=mesa: self.cambiar_estado_rapido(m),
                               bg='white', fg=color, font=("Arial", 7), cursor='hand2')
                btn.pack(pady=5)
                
                col += 1
                if col > 3:
                    col = 0
                    row += 1
                
                # Insertar en treeview
                self.tree.insert('', 'end', values=(
                    mesa['id'], mesa['numero_mesa'], mesa['capacidad'],
                    mesa['ubicacion'], mesa['estado']
                ))
            
            # Configurar grid
            for i in range(4):
                self.mapa_frame.grid_columnconfigure(i, weight=1)
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar mesas: {e}")
    
    def on_seleccionar(self, event):
        selected = self.tree.selection()
        if selected:
            self.mesa_seleccionada = self.tree.item(selected[0])['values']
    
    def agregar_mesa(self):
        numero = self.numero_entry.get().strip()
        capacidad = self.capacidad_entry.get().strip()
        ubicacion = self.ubicacion_combo.get()
        estado = self.estado_combo.get()
        
        if not numero or not capacidad:
            messagebox.showwarning("Advertencia", "Número y capacidad son obligatorios")
            return
        
        try:
            db.execute_query("INSERT INTO mesas (numero_mesa, capacidad, ubicacion, estado) VALUES (%s, %s, %s, %s)",
                           (int(numero), int(capacidad), ubicacion, estado))
            messagebox.showinfo("Éxito", f"Mesa {numero} agregada")
            self.numero_entry.delete(0, tk.END)
            self.capacidad_entry.delete(0, tk.END)
            self.capacidad_entry.insert(0, "4")
            self.ubicacion_combo.set('')
            self.estado_combo.set('disponible')
            self.cargar_mesas()
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def editar_mesa(self):
        if not self.mesa_seleccionada:
            messagebox.showwarning("Advertencia", "Seleccione una mesa")
            return
        
        ventana = tk.Toplevel(self)
        ventana.title("Editar Mesa")
        ventana.geometry("400x350")
        ventana.transient(self)
        ventana.grab_set()
        
        frame = tk.Frame(ventana, padx=20, pady=20)
        frame.pack(fill='both', expand=True)
        
        tk.Label(frame, text="Número:").grid(row=0, column=0, padx=10, pady=10)
        numero_entry = tk.Entry(frame, width=20)
        numero_entry.insert(0, self.mesa_seleccionada[1])
        numero_entry.grid(row=0, column=1, padx=10, pady=10)
        
        tk.Label(frame, text="Capacidad:").grid(row=1, column=0, padx=10, pady=10)
        capacidad_entry = tk.Entry(frame, width=20)
        capacidad_entry.insert(0, self.mesa_seleccionada[2])
        capacidad_entry.grid(row=1, column=1, padx=10, pady=10)
        
        tk.Label(frame, text="Ubicación:").grid(row=2, column=0, padx=10, pady=10)
        ubicacion_combo = ttk.Combobox(frame, values=["Terraza", "Salón Principal", "Salón VIP", "Barra"], width=17)
        ubicacion_combo.set(self.mesa_seleccionada[3])
        ubicacion_combo.grid(row=2, column=1, padx=10, pady=10)
        
        tk.Label(frame, text="Estado:").grid(row=3, column=0, padx=10, pady=10)
        estado_combo = ttk.Combobox(frame, values=["disponible", "ocupada", "reservada", "mantenimiento"], width=17, state='readonly')
        estado_combo.set(self.mesa_seleccionada[4])
        estado_combo.grid(row=3, column=1, padx=10, pady=10)
        
        def guardar():
            try:
                db.execute_query("UPDATE mesas SET numero_mesa=%s, capacidad=%s, ubicacion=%s, estado=%s WHERE id=%s",
                               (int(numero_entry.get()), int(capacidad_entry.get()), ubicacion_combo.get(), estado_combo.get(), self.mesa_seleccionada[0]))
                messagebox.showinfo("Éxito", "Mesa actualizada")
                ventana.destroy()
                self.cargar_mesas()
            except Exception as e:
                messagebox.showerror("Error", str(e))
        
        tk.Button(frame, text="Guardar", command=guardar, bg='#27ae60', fg='white', padx=20, cursor='hand2').grid(row=4, column=0, columnspan=2, pady=20)
    
    def eliminar_mesa(self):
        if not self.mesa_seleccionada:
            messagebox.showwarning("Advertencia", "Seleccione una mesa")
            return
        
        if messagebox.askyesno("Confirmar", f"¿Eliminar mesa {self.mesa_seleccionada[1]}?"):
            try:
                db.execute_query("DELETE FROM mesas WHERE id = %s", (self.mesa_seleccionada[0],))
                self.cargar_mesas()
                self.mesa_seleccionada = None
            except Exception as e:
                messagebox.showerror("Error", str(e))
    
    def cambiar_estado_rapido(self, mesa):
        estados = ["disponible", "ocupada", "reservada", "mantenimiento"]
        idx_actual = estados.index(mesa['estado'])
        nuevo = estados[(idx_actual + 1) % len(estados)]
        
        try:
            db.execute_query("UPDATE mesas SET estado=%s WHERE id=%s", (nuevo, mesa['id']))
            self.cargar_mesas()
        except Exception as e:
            messagebox.showerror("Error", str(e))