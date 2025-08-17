import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk, ImageDraw
import os

class VentanaUsuarios:
    def __init__(self, maestro, controlador):
        self.maestro = maestro
        self.controlador = controlador
        self.ruta_recursos = os.path.join(os.path.dirname(__file__), '..', 'recursos')
        
        self.estilo = ttk.Style()
        self.estilo.theme_use('clam')
        self.estilo.configure('TButton', background='#3498db', foreground='white', 
                              font=('Roboto', 12), borderwidth=0, padding=10)
        self.estilo.map('TButton', background=[('active', '#2980b9')])
        
        self.botones = []
        self.imagenes_hover = {}
        
        self.perfiles = [
            {"nombre": "Usuario", "icono": "usuario_icono.png", "comando": lambda: self.controlador.seleccionar_usuario("Usuario")},
            {"nombre": "Administrador", "icono": "administrador_icono.png", "comando": self.controlador.verificar_admin},
            {"nombre": "Invitado", "icono": "invitado_icono.png", "comando": lambda: self.controlador.seleccionar_usuario("Invitado")}
        ]
        
        self.fondo = None
        self.canvas = None

    def mostrar(self):
        for widget in self.maestro.winfo_children():
            widget.destroy()

        self.configurar_fondo()
        self.crear_contenido()

    def configurar_fondo(self):
        imagen_fondo = "fondo_seleccion_usuarios.jpg"
        ruta_imagen = os.path.join(self.ruta_recursos, imagen_fondo)
        
        ancho_ventana = self.maestro.winfo_width()
        alto_ventana = self.maestro.winfo_height()
        
        try:
            imagen = Image.open(ruta_imagen)
            imagen = imagen.resize((ancho_ventana, alto_ventana), Image.LANCZOS)
            self.fondo = ImageTk.PhotoImage(imagen)
            
            self.canvas = tk.Canvas(self.maestro, width=ancho_ventana, height=alto_ventana, highlightthickness=0)
            self.canvas.pack(fill=tk.BOTH, expand=True)
            self.canvas.create_image(0, 0, image=self.fondo, anchor="nw")
        except FileNotFoundError:
            print(f"No se pudo encontrar la imagen de fondo: {ruta_imagen}")
            self.maestro.configure(bg='#ecf0f1')
            self.canvas = tk.Canvas(self.maestro, width=ancho_ventana, height=alto_ventana, bg='#ecf0f1', highlightthickness=0)
            self.canvas.pack(fill=tk.BOTH, expand=True)

    def crear_contenido(self):
        self.cargar_logo()
        
        # Ajustamos el tamaño y posición del texto de bienvenida
        self.canvas.create_text(self.maestro.winfo_width() // 2, self.maestro.winfo_height() // 3, 
                                text="Bienvenido a GatOS", 
                                font=("Roboto", 36, "bold"), 
                                fill='#2c3e50')
        self.canvas.create_text(self.maestro.winfo_width() // 2, self.maestro.winfo_height() // 3 + 60, 
                                text="Seleccione un usuario:", 
                                font=("Roboto", 24), 
                                fill='#34495e')

        # Ajustamos la posición de los botones
        for i, perfil in enumerate(self.perfiles):
            self.crear_boton_con_imagen(perfil["icono"], perfil["nombre"], perfil["comando"], i)

        boton_apagar = tk.Button(self.maestro, text="❌", font=("Roboto", 16), bg='#e74c3c', fg='white',
                                 bd=0, command=self.controlador.confirmar_apagado, padx=10, pady=5)
        boton_apagar.place(relx=1.0, rely=0.0, x=-10, y=10, anchor="ne")

    def cargar_logo(self):
        try:
            logo_path = os.path.join(self.ruta_recursos, 'gato_logo.png')
            logo_img = Image.open(logo_path)
            logo_img = logo_img.resize((200, 150), Image.LANCZOS)  # Ajustamos el tamaño del logo
            logo_photo = ImageTk.PhotoImage(logo_img)
            
            self.canvas.create_image(self.maestro.winfo_width() // 2, self.maestro.winfo_height() // 6, 
                                     image=logo_photo, anchor="center")
            self.canvas.image = logo_photo
        except Exception as e:
            print(f"Error al cargar el logo: {e}")
            self.canvas.create_text(self.maestro.winfo_width() // 2, self.maestro.winfo_height() // 6, 
                                    text="🐱 GatOS", 
                                    font=("Roboto", 36, "bold"), 
                                    fill='#2c3e50')
    
    def crear_boton_con_imagen(self, imagen_nombre, texto, comando, indice):
        try:
            imagen_path = os.path.join(self.ruta_recursos, imagen_nombre)
            imagen = Image.open(imagen_path)
            imagen = imagen.resize((100, 100), Image.LANCZOS)  # Ajustamos el tamaño de los iconos
            imagen = imagen.convert("RGBA")
            
            tamaño = 120  # Ajustamos el tamaño del círculo
            mascara = Image.new('L', (tamaño, tamaño), 0)
            draw = ImageDraw.Draw(mascara)
            draw.ellipse((0, 0, tamaño, tamaño), fill=255)
            
            fondo = Image.new('RGBA', (tamaño, tamaño), (255, 255, 255, 0))
            fondo.paste(imagen, (10, 10), imagen)  # Centramos la imagen en el círculo
            fondo.putalpha(mascara)
            
            imagen_tk = ImageTk.PhotoImage(fondo)

            imagen_hover = Image.new('RGBA', (tamaño, tamaño), (255, 255, 255, 0))
            draw = ImageDraw.Draw(imagen_hover)
            draw.ellipse((0, 0, tamaño, tamaño), outline=(52, 152, 219, 200), width=4)
            imagen_hover.paste(fondo, (0, 0), fondo)
            imagen_hover_tk = ImageTk.PhotoImage(imagen_hover)

            # Ajustamos la posición de los botones
            x = self.maestro.winfo_width() // 2 + (indice - 1) * 250
            y = self.maestro.winfo_height() * 2 // 3

            boton_id = self.canvas.create_image(x, y, image=imagen_tk)
            texto_id = self.canvas.create_text(x, y + 80, text=texto, fill='#2c3e50', font=('Roboto', 18, 'bold'))
            
            self.canvas.tag_bind(boton_id, '<Enter>', lambda e, b=boton_id, i=imagen_hover_tk: self.hover_enter(b, i))
            self.canvas.tag_bind(boton_id, '<Leave>', lambda e, b=boton_id, i=imagen_tk: self.hover_leave(b, i))
            self.canvas.tag_bind(boton_id, '<Button-1>', lambda e, c=comando: self.click_boton(c))
            self.canvas.tag_bind(texto_id, '<Button-1>', lambda e, c=comando: self.click_boton(c))

            self.botones.append((boton_id, texto_id, imagen_tk))
            self.imagenes_hover[boton_id] = imagen_hover_tk

        except Exception as e:
            print(f"Error al cargar la imagen {imagen_nombre}: {e}")
            boton_id = self.canvas.create_rectangle(x-60, y-60, x+60, y+60, fill='#3498db', outline='')
            texto_id = self.canvas.create_text(x, y, text=texto, fill='white', font=('Roboto', 18, 'bold'))
            self.canvas.tag_bind(boton_id, '<Button-1>', lambda e, c=comando: self.click_boton(c))
            self.canvas.tag_bind(texto_id, '<Button-1>', lambda e, c=comando: self.click_boton(c))
            self.botones.append((boton_id, texto_id, None))

    def hover_enter(self, item_id, imagen_hover):
        self.canvas.itemconfig(item_id, image=imagen_hover)

    def hover_leave(self, item_id, imagen_normal):
        self.canvas.itemconfig(item_id, image=imagen_normal)

    def click_boton(self, comando):
        comando()