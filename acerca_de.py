import tkinter as tk
from tkinter import ttk
import webbrowser

class AcercaDeFrame(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.pack(fill='both', expand=True)
        
        # Canvas con scroll
        canvas = tk.Canvas(self, bg='#ecf0f1')
        scrollbar = ttk.Scrollbar(self, orient='vertical', command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#ecf0f1')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Contenido
        self.setup_content(scrollable_frame)
    
    def setup_content(self, parent):
        # Título
        title_frame = tk.Frame(parent, bg='#3498db', height=80)
        title_frame.pack(fill='x', pady=(0, 20))
        title_frame.pack_propagate(False)
        
        tk.Label(title_frame, text="🍽️ Restosoftwr 🍽️", 
                font=("Arial", 22, "bold"), bg='#3498db', fg='white').pack(pady=20)
        
        # Frame de información
        info_frame = tk.Frame(parent, bg='white')
        info_frame.pack(fill='both', expand=True, padx=30, pady=20)
        
        # Logo
        icon_frame = tk.Frame(info_frame, bg='#ecf0f1', relief='ridge', bd=2)
        icon_frame.pack(pady=20)
        tk.Label(icon_frame, text="🍽️", font=("Segoe UI", 64), bg='#ecf0f1', fg='#3498db').pack(padx=40, pady=20)
        
        # Nombre
        tk.Label(info_frame, text="RestoSoftwr", 
                font=("Arial", 24, "bold"), fg='#2c3e50', bg='white').pack(pady=(10, 5))
        tk.Label(info_frame, text="Sistema Profesional de Gestión de Restaurantes", 
                font=("Arial", 11), fg='#7f8c8d', bg='white').pack(pady=(0, 20))
        
        # Separador
        tk.Frame(info_frame, bg='#3498db', height=2).pack(fill='x', padx=50, pady=10)
        
        # Desarrollador
        dev_frame = tk.LabelFrame(info_frame, text="DESARROLLADO POR:", 
                                  font=("Arial", 11, "bold"), fg='#3498db', 
                                  bg='white', padx=20, pady=10)
        dev_frame.pack(fill='x', pady=10)
        tk.Label(dev_frame, text="Efraín Coral", font=("Arial", 11), bg='white').pack(pady=5)
        
        # Ubicación
        loc_frame = tk.LabelFrame(info_frame, text="UBICACIÓN", 
                                  font=("Arial", 11, "bold"), fg='#3498db', 
                                  bg='white', padx=20, pady=10)
        loc_frame.pack(fill='x', pady=10)
        tk.Label(loc_frame, text="Cra 5 # 13-03", font=("Arial", 11), bg='white').pack()
        tk.Label(loc_frame, text="Pasto - Nariño, Colombia", font=("Arial", 11), bg='white').pack(pady=(0, 5))
        
        # Contacto
        contact_frame = tk.LabelFrame(info_frame, text="CONTACTO", 
                                      font=("Arial", 11, "bold"), fg='#3498db', 
                                      bg='white', padx=20, pady=10)
        contact_frame.pack(fill='x', pady=10)
        
        email = tk.Label(contact_frame, text="efrain.coral@restosoftwr.com", 
                         font=("Arial", 10), bg='white', fg='#3498db', cursor='hand2')
        email.pack(pady=2)
        email.bind('<Button-1>', lambda e: webbrowser.open('mailto:efrain.coral@restosoftwr.com'))
        
        web = tk.Label(contact_frame, text="www.restosoftwr.com", 
                       font=("Arial", 10), bg='white', fg='#3498db', cursor='hand2')
        web.pack(pady=2)
        web.bind('<Button-1>', lambda e: webbrowser.open('https://www.restosoftwr.com'))
        
        # Redes Sociales
        social_frame = tk.LabelFrame(info_frame, text="REDES SOCIALES", 
                                     font=("Arial", 11, "bold"), fg='#3498db', 
                                     bg='white', padx=20, pady=10)
        social_frame.pack(fill='x', pady=10)
        
        # Facebook
        fb_frame = tk.Frame(social_frame, bg='white')
        fb_frame.pack(pady=3)
        tk.Label(fb_frame, text="📘", font=("Arial", 12), bg='white').pack(side='left')
        fb = tk.Label(fb_frame, text="facebook.com/restosoftwr", font=("Arial", 10), 
                      bg='white', fg='#3498db', cursor='hand2')
        fb.pack(side='left', padx=5)
        fb.bind('<Button-1>', lambda e: webbrowser.open('https://facebook.com/restosoftwr'))
        
        # Instagram
        ig_frame = tk.Frame(social_frame, bg='white')
        ig_frame.pack(pady=3)
        tk.Label(ig_frame, text="📸", font=("Arial", 12), bg='white').pack(side='left')
        ig = tk.Label(ig_frame, text="instagram.com/restosoftwr", font=("Arial", 10), 
                      bg='white', fg='#3498db', cursor='hand2')
        ig.pack(side='left', padx=5)
        ig.bind('<Button-1>', lambda e: webbrowser.open('https://instagram.com/restosoftwr'))
        
        # Twitter
        tw_frame = tk.Frame(social_frame, bg='white')
        tw_frame.pack(pady=3)
        tk.Label(tw_frame, text="🐦", font=("Arial", 12), bg='white').pack(side='left')
        tw = tk.Label(tw_frame, text="twitter.com/restosoftwr", font=("Arial", 10), 
                      bg='white', fg='#3498db', cursor='hand2')
        tw.pack(side='left', padx=5)
        tw.bind('<Button-1>', lambda e: webbrowser.open('https://twitter.com/restosoftwr'))
        
        # Copyright
        copy_frame = tk.Frame(info_frame, bg='#2c3e50')
        copy_frame.pack(fill='x', pady=(20, 0))
        tk.Label(copy_frame, 
                text="© 2026 RestoSoftwr - Todos los derechos reservados\n"
                     "Protegido por la ley de derechos de autor",
                font=("Arial", 8), bg='#2c3e50', fg='white', justify='center').pack(pady=10)
        
        # Versión
        version_frame = tk.Frame(parent, bg='#ecf0f1', height=30)
        version_frame.pack(fill='x', side='bottom')
        tk.Label(version_frame, text="Versión 1.0 | Build 2026", 
                font=("Arial", 8), bg='#ecf0f1', fg='#7f8c8d').pack(pady=5)