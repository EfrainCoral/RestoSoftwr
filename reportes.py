import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from config_db import db
from datetime import datetime
import matplotlib
matplotlib.use('Agg')  # Usar backend sin interfaz gráfica
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
import os
import subprocess
import warnings
warnings.filterwarnings('ignore')  # Ignorar todas las advertencias

class ReportesFrame(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.pack(fill='both', expand=True)
        
        # Título
        header_frame = tk.Frame(self, bg='#9b59b6', height=50)
        header_frame.pack(fill='x')
        tk.Label(header_frame, text="📊 REPORTES Y ESTADÍSTICAS", 
                font=("Arial", 16, "bold"), bg='#9b59b6', fg='white').pack(pady=10)
        
        # Notebook
        notebook = ttk.Notebook(self)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Pestaña Mensual
        self.mensual_frame = tk.Frame(notebook)
        notebook.add(self.mensual_frame, text="📅 Reporte Mensual")
        self.setup_mensual_tab()
        
        # Pestaña Anual
        self.anual_frame = tk.Frame(notebook)
        notebook.add(self.anual_frame, text="📊 Reporte Anual")
        self.setup_anual_tab()
        
        # Pestaña Top Productos
        self.top_frame = tk.Frame(notebook)
        notebook.add(self.top_frame, text="🏆 Top Productos")
        self.setup_top_tab()
        
        # Pestaña Inventario
        self.inventario_frame = tk.Frame(notebook)
        notebook.add(self.inventario_frame, text="📦 Estado Inventario")
        self.setup_inventario_tab()
    
    def setup_mensual_tab(self):
        control_frame = tk.Frame(self.mensual_frame)
        control_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(control_frame, text="Año:").pack(side='left', padx=5)
        self.anio_var = tk.StringVar(value=str(datetime.now().year))
        ttk.Combobox(control_frame, textvariable=self.anio_var, 
                    values=[str(y) for y in range(2020, datetime.now().year+1)], width=8).pack(side='left', padx=5)
        
        tk.Label(control_frame, text="Mes:").pack(side='left', padx=5)
        self.mes_var = tk.StringVar(value="Enero")
        meses = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", 
                "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
        ttk.Combobox(control_frame, textvariable=self.mes_var, values=meses, width=12, state='readonly').pack(side='left', padx=5)
        
        tk.Button(control_frame, text="Generar", command=self.generar_mensual,
                 bg='#3498db', fg='white', padx=20, cursor='hand2').pack(side='left', padx=20)
        tk.Button(control_frame, text="📄 Exportar PDF", command=self.exportar_mensual_pdf,
                 bg='#e74c3c', fg='white', padx=20, cursor='hand2').pack(side='left', padx=5)
        
        tree_frame = tk.LabelFrame(self.mensual_frame, text="Ventas del Mes", font=("Arial", 10, "bold"))
        tree_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        columns = ("Fecha", "Total", "Método", "Vendedor", "Mesa", "Cliente")
        self.mensual_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=12)
        for col in columns:
            self.mensual_tree.heading(col, text=col)
            self.mensual_tree.column(col, width=120)
        
        scroll = ttk.Scrollbar(tree_frame, orient='vertical', command=self.mensual_tree.yview)
        self.mensual_tree.configure(yscrollcommand=scroll.set)
        self.mensual_tree.pack(side='left', fill='both', expand=True)
        scroll.pack(side='right', fill='y')
        
        stats_frame = tk.Frame(self.mensual_frame, bg='#ecf0f1', height=50)
        stats_frame.pack(fill='x', side='bottom')
        self.mensual_total_label = tk.Label(stats_frame, text="Total: $0", font=("Arial", 12, "bold"), fg='#27ae60')
        self.mensual_total_label.pack(side='left', padx=20, pady=10)
        self.mensual_cantidad_label = tk.Label(stats_frame, text="Ventas: 0", font=("Arial", 11))
        self.mensual_cantidad_label.pack(side='left', padx=20, pady=10)
        
        self.ventas_mensuales = []
    
    def setup_anual_tab(self):
        control_frame = tk.Frame(self.anual_frame)
        control_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(control_frame, text="Año:").pack(side='left', padx=5)
        self.anio_anual_var = tk.StringVar(value=str(datetime.now().year))
        ttk.Combobox(control_frame, textvariable=self.anio_anual_var, 
                    values=[str(y) for y in range(2020, datetime.now().year+1)], width=8).pack(side='left', padx=5)
        
        tk.Button(control_frame, text="Generar", command=self.generar_anual,
                 bg='#3498db', fg='white', padx=20, cursor='hand2').pack(side='left', padx=20)
        tk.Button(control_frame, text="📄 Exportar PDF", command=self.exportar_anual_pdf,
                 bg='#e74c3c', fg='white', padx=20, cursor='hand2').pack(side='left', padx=5)
        
        tree_frame = tk.LabelFrame(self.anual_frame, text="Resumen Mensual", font=("Arial", 10, "bold"))
        tree_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        columns = ("Mes", "Cantidad", "Total")
        self.anual_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=12)
        for col in columns:
            self.anual_tree.heading(col, text=col)
            self.anual_tree.column(col, width=150)
        
        scroll = ttk.Scrollbar(tree_frame, orient='vertical', command=self.anual_tree.yview)
        self.anual_tree.configure(yscrollcommand=scroll.set)
        self.anual_tree.pack(side='left', fill='both', expand=True)
        scroll.pack(side='right', fill='y')
        
        self.anual_total_label = tk.Label(self.anual_frame, text="Total anual: $0", font=("Arial", 14, "bold"), fg='#27ae60')
        self.anual_total_label.pack(pady=10)
        
        self.datos_anuales = []
    
    def setup_top_tab(self):
        control_frame = tk.Frame(self.top_frame)
        control_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(control_frame, text="Período:").pack(side='left', padx=5)
        self.periodo_var = tk.StringVar(value="mes")
        ttk.Combobox(control_frame, textvariable=self.periodo_var,
                    values=["mes", "trimestre", "año"], width=12, state='readonly').pack(side='left', padx=5)
        
        tk.Button(control_frame, text="Actualizar", command=self.actualizar_top,
                 bg='#3498db', fg='white', padx=20, cursor='hand2').pack(side='left', padx=20)
        tk.Button(control_frame, text="📄 Exportar PDF", command=self.exportar_top_pdf,
                 bg='#e74c3c', fg='white', padx=20, cursor='hand2').pack(side='left', padx=5)
        
        tree_frame = tk.LabelFrame(self.top_frame, text="Productos Más Vendidos", font=("Arial", 10, "bold"))
        tree_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        columns = ("Producto", "Cantidad", "Total")
        self.top_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=12)
        for col in columns:
            self.top_tree.heading(col, text=col)
            self.top_tree.column(col, width=180)
        
        scroll = ttk.Scrollbar(tree_frame, orient='vertical', command=self.top_tree.yview)
        self.top_tree.configure(yscrollcommand=scroll.set)
        self.top_tree.pack(side='left', fill='both', expand=True)
        scroll.pack(side='right', fill='y')
        
        self.top_data = []
        self.actualizar_top()
    
    def setup_inventario_tab(self):
        tree_frame = tk.LabelFrame(self.inventario_frame, text="Inventario Actual", font=("Arial", 10, "bold"))
        tree_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        columns = ("Producto", "Stock", "Mínimo", "Unidad", "Estado")
        self.inventario_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        for col in columns:
            self.inventario_tree.heading(col, text=col)
            self.inventario_tree.column(col, width=130)
        
        scroll = ttk.Scrollbar(tree_frame, orient='vertical', command=self.inventario_tree.yview)
        self.inventario_tree.configure(yscrollcommand=scroll.set)
        self.inventario_tree.pack(side='left', fill='both', expand=True)
        scroll.pack(side='right', fill='y')
        
        btn_frame = tk.Frame(self.inventario_frame)
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="Actualizar", command=self.actualizar_inventario,
                 bg='#3498db', fg='white', padx=20, cursor='hand2').pack(side='left', padx=5)
        tk.Button(btn_frame, text="📄 Exportar PDF", command=self.exportar_inventario_pdf,
                 bg='#e74c3c', fg='white', padx=20, cursor='hand2').pack(side='left', padx=5)
        
        self.actualizar_inventario()
    
    def generar_mensual(self):
        for row in self.mensual_tree.get_children():
            self.mensual_tree.delete(row)
        
        meses_map = {"Enero": 1, "Febrero": 2, "Marzo": 3, "Abril": 4, "Mayo": 5, "Junio": 6,
                    "Julio": 7, "Agosto": 8, "Septiembre": 9, "Octubre": 10, "Noviembre": 11, "Diciembre": 12}
        mes = meses_map.get(self.mes_var.get(), 1)
        anio = self.anio_var.get()
        
        try:
            query = """
                SELECT v.fecha, v.total, v.metodo_pago, u.username, m.numero_mesa, c.nombre as cliente
                FROM ventas v
                LEFT JOIN usuarios u ON v.id_usuario = u.id
                LEFT JOIN mesas m ON v.id_mesa = m.id
                LEFT JOIN clientes c ON v.id_cliente = c.id
                WHERE MONTH(v.fecha) = %s AND YEAR(v.fecha) = %s
                ORDER BY v.fecha DESC
            """
            ventas = db.execute_query(query, (mes, anio), fetch=True)
            self.ventas_mensuales = ventas
            
            total = 0
            for v in ventas:
                total += v['total']
                self.mensual_tree.insert('', 'end', values=(
                    v['fecha'].strftime("%d/%m/%Y %H:%M"),
                    f"${v['total']:,.0f}",
                    v['metodo_pago'],
                    v['username'] or 'N/A',
                    v['numero_mesa'] or 'N/A',
                    v['cliente'] or 'Consumidor final'
                ))
            
            self.mensual_total_label.config(text=f"Total: ${total:,.0f}")
            self.mensual_cantidad_label.config(text=f"Ventas: {len(ventas)}")
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def generar_anual(self):
        for row in self.anual_tree.get_children():
            self.anual_tree.delete(row)
        
        meses = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", 
                "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
        anio = self.anio_anual_var.get()
        datos = []
        total_anual = 0
        
        try:
            for i, mes in enumerate(meses, 1):
                result = db.execute_query("SELECT COUNT(*) as cant, SUM(total) as total FROM ventas WHERE MONTH(fecha) = %s AND YEAR(fecha) = %s", (i, anio), fetch=True)
                cantidad = result[0]['cant'] or 0
                total = result[0]['total'] or 0
                datos.append({'mes': mes, 'cantidad': cantidad, 'total': total})
                total_anual += total
                self.anual_tree.insert('', 'end', values=(mes, cantidad, f"${total:,.0f}"))
            
            self.datos_anuales = datos
            self.anual_total_label.config(text=f"Total anual: ${total_anual:,.0f}")
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def actualizar_top(self):
        for row in self.top_tree.get_children():
            self.top_tree.delete(row)
        
        periodo = self.periodo_var.get()
        if periodo == "mes":
            cond = "MONTH(fecha) = MONTH(CURRENT_DATE) AND YEAR(fecha) = YEAR(CURRENT_DATE)"
        elif periodo == "trimestre":
            cond = "QUARTER(fecha) = QUARTER(CURRENT_DATE) AND YEAR(fecha) = YEAR(CURRENT_DATE)"
        else:
            cond = "YEAR(fecha) = YEAR(CURRENT_DATE)"
        
        try:
            query = f"""
                SELECT p.nombre, SUM(dv.cantidad) as cant, SUM(dv.subtotal) as total
                FROM detalle_venta dv
                JOIN platos p ON dv.id_plato = p.id
                JOIN ventas v ON dv.id_venta = v.id
                WHERE {cond}
                GROUP BY dv.id_plato
                ORDER BY cant DESC
                LIMIT 10
            """
            productos = db.execute_query(query, fetch=True)
            self.top_data = productos
            
            for p in productos:
                self.top_tree.insert('', 'end', values=(p['nombre'], p['cant'], f"${p['total']:,.0f}"))
        except Exception as e:
            pass  # No mostrar error si no hay datos
    
    def actualizar_inventario(self):
        for row in self.inventario_tree.get_children():
            self.inventario_tree.delete(row)
        
        try:
            productos = db.execute_query("SELECT nombre, stock, stock_minimo, unidad FROM productos ORDER BY nombre", fetch=True)
            for p in productos:
                estado = "⚠️ Bajo stock" if p['stock'] <= p['stock_minimo'] else "✅ Normal"
                self.inventario_tree.insert('', 'end', values=(p['nombre'], p['stock'], p['stock_minimo'], p['unidad'], estado))
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def exportar_mensual_pdf(self):
        if not self.ventas_mensuales:
            messagebox.showwarning("Advertencia", "Primero genere el reporte")
            return
        
        file_path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")], initialfile=f"Reporte_Mensual.pdf")
        if not file_path:
            return
        
        try:
            doc = SimpleDocTemplate(file_path, pagesize=A4)
            styles = getSampleStyleSheet()
            elements = []
            
            elements.append(Paragraph("RESTOSOFTWR", ParagraphStyle('Title', parent=styles['Heading1'], fontSize=16, alignment=TA_CENTER)))
            elements.append(Paragraph(f"Reporte Mensual - {self.mes_var.get()} {self.anio_var.get()}", ParagraphStyle('Sub', parent=styles['Heading2'], fontSize=12, alignment=TA_CENTER)))
            elements.append(Spacer(1, 20))
            
            data = [["Fecha", "Total", "Método", "Vendedor", "Mesa", "Cliente"]]
            for v in self.ventas_mensuales:
                data.append([v['fecha'].strftime("%d/%m/%Y %H:%M"), f"${v['total']:,.0f}", v['metodo_pago'], v['username'] or 'N/A', str(v['numero_mesa'] or 'N/A'), v['cliente'] or 'Consumidor final'])
            
            table = Table(data, colWidths=[70, 60, 60, 70, 40, 80])
            table.setStyle(TableStyle([('BACKGROUND', (0,0), (-1,0), colors.grey), ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke), ('ALIGN', (0,0), (-1,-1), 'CENTER'), ('GRID', (0,0), (-1,-1), 0.5, colors.black)]))
            elements.append(table)
            
            doc.build(elements)
            os.startfile(file_path) if os.name == 'nt' else subprocess.run(['xdg-open', file_path])
            messagebox.showinfo("Éxito", "PDF guardado")
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def exportar_anual_pdf(self):
        if not self.datos_anuales:
            messagebox.showwarning("Advertencia", "Primero genere el reporte")
            return
        
        file_path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")], initialfile=f"Reporte_Anual.pdf")
        if not file_path:
            return
        
        try:
            doc = SimpleDocTemplate(file_path, pagesize=landscape(A4))
            styles = getSampleStyleSheet()
            elements = []
            
            elements.append(Paragraph("RESTOSOFTWR", ParagraphStyle('Title', parent=styles['Heading1'], fontSize=16, alignment=TA_CENTER)))
            elements.append(Paragraph(f"Reporte Anual {self.anio_anual_var.get()}", ParagraphStyle('Sub', parent=styles['Heading2'], fontSize=12, alignment=TA_CENTER)))
            elements.append(Spacer(1, 20))
            
            data = [["Mes", "Cantidad Ventas", "Total"]]
            total_anual = 0
            for d in self.datos_anuales:
                data.append([d['mes'], d['cantidad'], f"${d['total']:,.0f}"])
                total_anual += d['total']
            data.append(["", "TOTAL", f"${total_anual:,.0f}"])
            
            table = Table(data, colWidths=[100, 100, 120])
            table.setStyle(TableStyle([('BACKGROUND', (0,0), (-1,0), colors.grey), ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke), ('ALIGN', (0,0), (-1,-1), 'CENTER'), ('GRID', (0,0), (-1,-1), 0.5, colors.black)]))
            elements.append(table)
            
            doc.build(elements)
            os.startfile(file_path) if os.name == 'nt' else subprocess.run(['xdg-open', file_path])
            messagebox.showinfo("Éxito", "PDF guardado")
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def exportar_top_pdf(self):
        if not self.top_data:
            messagebox.showwarning("Advertencia", "No hay datos")
            return
        
        file_path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")], initialfile=f"Top_Productos.pdf")
        if not file_path:
            return
        
        try:
            doc = SimpleDocTemplate(file_path, pagesize=A4)
            styles = getSampleStyleSheet()
            elements = []
            
            elements.append(Paragraph("RESTOSOFTWR", ParagraphStyle('Title', parent=styles['Heading1'], fontSize=16, alignment=TA_CENTER)))
            elements.append(Paragraph("Top 10 Productos Más Vendidos", ParagraphStyle('Sub', parent=styles['Heading2'], fontSize=12, alignment=TA_CENTER)))
            elements.append(Spacer(1, 20))
            
            data = [["Producto", "Cantidad", "Total"]]
            for p in self.top_data:
                data.append([p['nombre'], p['cant'], f"${p['total']:,.0f}"])
            
            table = Table(data, colWidths=[200, 100, 120])
            table.setStyle(TableStyle([('BACKGROUND', (0,0), (-1,0), colors.grey), ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke), ('ALIGN', (0,0), (-1,-1), 'CENTER'), ('GRID', (0,0), (-1,-1), 0.5, colors.black)]))
            elements.append(table)
            
            doc.build(elements)
            os.startfile(file_path) if os.name == 'nt' else subprocess.run(['xdg-open', file_path])
            messagebox.showinfo("Éxito", "PDF guardado")
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def exportar_inventario_pdf(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")], initialfile=f"Inventario.pdf")
        if not file_path:
            return
        
        try:
            doc = SimpleDocTemplate(file_path, pagesize=A4)
            styles = getSampleStyleSheet()
            elements = []
            
            elements.append(Paragraph("RESTOSOFTWR", ParagraphStyle('Title', parent=styles['Heading1'], fontSize=16, alignment=TA_CENTER)))
            elements.append(Paragraph("Reporte de Inventario", ParagraphStyle('Sub', parent=styles['Heading2'], fontSize=12, alignment=TA_CENTER)))
            elements.append(Paragraph(f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}", ParagraphStyle('Date', parent=styles['Normal'], alignment=TA_CENTER)))
            elements.append(Spacer(1, 20))
            
            data = [["Producto", "Stock", "Mínimo", "Unidad", "Estado"]]
            productos = db.execute_query("SELECT nombre, stock, stock_minimo, unidad FROM productos ORDER BY nombre", fetch=True)
            bajo = 0
            for p in productos:
                estado = "BAJO STOCK" if p['stock'] <= p['stock_minimo'] else "Normal"
                if p['stock'] <= p['stock_minimo']:
                    bajo += 1
                data.append([p['nombre'], p['stock'], p['stock_minimo'], p['unidad'], estado])
            
            table = Table(data, colWidths=[150, 70, 70, 70, 80])
            table.setStyle(TableStyle([('BACKGROUND', (0,0), (-1,0), colors.grey), ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke), ('ALIGN', (0,0), (-1,-1), 'CENTER'), ('GRID', (0,0), (-1,-1), 0.5, colors.black)]))
            elements.append(table)
            elements.append(Spacer(1, 20))
            elements.append(Paragraph(f"Total productos con bajo stock: {bajo}", styles['Normal']))
            
            doc.build(elements)
            os.startfile(file_path) if os.name == 'nt' else subprocess.run(['xdg-open', file_path])
            messagebox.showinfo("Éxito", "PDF guardado")
        except Exception as e:
            messagebox.showerror("Error", str(e))