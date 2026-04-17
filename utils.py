from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm, mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
from datetime import datetime
import tempfile
import os
import subprocess

def generar_factura(id_venta, datos_venta, items, total):
    """
    Genera un PDF de factura profesional
    
    Parámetros:
    - id_venta: Número de factura
    - datos_venta: dict con 'vendedor', 'metodo_pago', 'mesa', 'cliente'
    - items: lista de dict con 'plato', 'cantidad', 'precio', 'subtotal'
    - total: Total de la venta
    """
    pdf_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    pdf_file.close()
    
    # Configuración de página (tamaño ticket 80mm x 297mm)
    doc = SimpleDocTemplate(pdf_file.name, pagesize=(80*mm, 297*mm),
                           leftMargin=5*mm, rightMargin=5*mm, 
                           topMargin=10*mm, bottomMargin=10*mm)
    
    styles = getSampleStyleSheet()
    
    # Estilos personalizados
    header_style = ParagraphStyle(
        'CustomHeader',
        parent=styles['Heading1'],
        fontSize=14,
        alignment=TA_CENTER,
        spaceAfter=10
    )
    
    title_style = ParagraphStyle(
        'TitleStyle',
        parent=styles['Heading2'],
        fontSize=11,
        alignment=TA_CENTER,
        spaceAfter=5
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=9,
        alignment=TA_LEFT
    )
    
    center_style = ParagraphStyle(
        'CenterStyle',
        parent=styles['Normal'],
        fontSize=9,
        alignment=TA_CENTER
    )
    
    right_style = ParagraphStyle(
        'RightStyle',
        parent=styles['Normal'],
        fontSize=9,
        alignment=TA_RIGHT
    )
    
    elements = []
    
    # Encabezado
    elements.append(Paragraph("<b>RESTOSOFTWR</b>", header_style))
    elements.append(Paragraph("NIT: 900.123.456-7", center_style))
    elements.append(Paragraph("Calle 13 # 5-03, Pasto-Nariño", center_style))
    elements.append(Paragraph("Tel: (57) 3126547687", center_style))
    elements.append(Spacer(1, 5*mm))
    
    # Línea separadora
    elements.append(Paragraph("-" * 35, center_style))
    
    # Datos de la factura
    elements.append(Paragraph(f"<b>FACTURA No: {id_venta}</b>", title_style))
    elements.append(Paragraph(f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}", normal_style))
    elements.append(Paragraph(f"Mesa: {datos_venta.get('mesa', 'N/A')}", normal_style))
    elements.append(Paragraph(f"Cliente: {datos_venta.get('cliente', 'Consumidor final')}", normal_style))
    elements.append(Paragraph(f"Vendedor: {datos_venta.get('vendedor', 'Admin')}", normal_style))
    elements.append(Paragraph(f"Método de pago: {datos_venta.get('metodo_pago', 'Efectivo')}", normal_style))
    elements.append(Spacer(1, 5*mm))
    elements.append(Paragraph("-" * 35, center_style))
    
    # Tabla de productos
    table_data = [["Cant", "Producto", "Precio", "Subtotal"]]
    for item in items:
        table_data.append([
            str(item['cantidad']),
            item['plato'][:25],
            f"${item['precio']:,.0f}",
            f"${item['subtotal']:,.0f}"
        ])
    
    col_widths = [12*mm, 28*mm, 18*mm, 18*mm]
    
    table = Table(table_data, colWidths=col_widths)
    table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -2), 0.5, colors.black),
        ('BOX', (0, -1), (-1, -1), 1, colors.black),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 5*mm))
    
    # Total
    elements.append(Paragraph(f"<b>TOTAL: ${total:,.0f}</b>", 
                              ParagraphStyle('Total', parent=styles['Heading2'], 
                                            alignment=TA_RIGHT, fontSize=12)))
    
    elements.append(Spacer(1, 10*mm))
    elements.append(Paragraph("¡Gracias por su compra!", 
                              ParagraphStyle('Footer', parent=styles['Normal'], 
                                            alignment=TA_CENTER, fontSize=9)))
    elements.append(Paragraph("www.restosoftwr.com", 
                              ParagraphStyle('Footer2', parent=styles['Normal'], 
                                            alignment=TA_CENTER, fontSize=8)))
    
    # Construir PDF
    doc.build(elements)
    
    # Abrir el PDF
    if os.name == 'nt':  # Windows
        os.startfile(pdf_file.name)
    elif os.name == 'posix':  # Linux/Mac
        subprocess.run(['xdg-open', pdf_file.name])
    
    return pdf_file.name


def validar_stock_productos(id_plato, cantidad):
    """
    Verifica si hay suficiente stock para preparar un plato
    
    Retorna:
    - (True, "OK") si hay stock suficiente
    - (False, mensaje_error) si no hay stock
    """
    from config_db import db
    
    query = """
        SELECT p.id, p.nombre, p.stock, r.cantidad as necesita
        FROM receta r
        JOIN productos p ON r.id_producto = p.id
        WHERE r.id_plato = %s
    """
    productos_necesarios = db.execute_query(query, (id_plato,), fetch=True)
    
    if not productos_necesarios:
        return True, "OK"
    
    for prod in productos_necesarios:
        stock_requerido = prod['necesita'] * cantidad
        if prod['stock'] < stock_requerido:
            return False, f"No hay suficiente {prod['nombre']}. Stock: {prod['stock']}, Necesita: {stock_requerido}"
    
    return True, "OK"


def descontar_stock(id_plato, cantidad):
    """
    Descuenta el stock de los productos necesarios para un plato
    """
    from config_db import db
    
    query = """
        SELECT id_producto, cantidad
        FROM receta
        WHERE id_plato = %s
    """
    productos = db.execute_query(query, (id_plato,), fetch=True)
    
    for prod in productos:
        db.execute_query("UPDATE productos SET stock = stock - %s WHERE id = %s", 
                        (prod['cantidad'] * cantidad, prod['id_producto']))