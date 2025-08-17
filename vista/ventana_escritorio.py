import tkinter as tk
from tkinter import PhotoImage
from PIL import Image, ImageTk, ImageDraw
import time
import os
import logging

class VentanaEscritorio(tk.Toplevel):
    
    def __init__(self, master, controlador):
        self.master = master
        self.controlador = controlador
        self.reloj = None
        self.reloj_after_id = None
        self.fondo = None
        self.ruta_recursos = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'recursos'))
        self.canvas = None
        self.barra_tareas = None
        self.menu_inicio_abierto = False
        self.iconos_barra_tareas = {}

    def mostrar(self):
        
        print(f"Ruta de recursos: {self.ruta_recursos}")
        
        for widget in self.master.winfo_children():
            widget.destroy()

        self.configurar_fondo()
        self.crear_iconos_escritorio()
        self.crear_etiqueta_usuario()
        self.crear_barra_tareas()

    def configurar_fondo(self):
        tipo_usuario = self.controlador.usuario_actual.tipo
        imagen_fondo = {
            "Administrador": "administrador_fondo.png",
            "Usuario": "usuario_fondo.png",
            "Invitado": "invitado_fondo.png"
        }.get(tipo_usuario, "fondo.png")

        ruta_imagen = os.path.join(self.ruta_recursos, imagen_fondo)
        
        altura_barra_tareas = 50
        ancho_ventana = self.master.winfo_width()
        alto_ventana = self.master.winfo_height()
        
        try:
            imagen = Image.open(ruta_imagen)
            imagen = imagen.resize((ancho_ventana, alto_ventana), Image.LANCZOS)
            self.fondo = ImageTk.PhotoImage(imagen)
            
            self.canvas = tk.Canvas(self.master, width=ancho_ventana, height=alto_ventana - altura_barra_tareas)
            self.canvas.pack(fill=tk.BOTH, expand=True)
            self.canvas.create_image(0, 0, image=self.fondo, anchor="nw")
        except FileNotFoundError:
            print(f"No se pudo encontrar la imagen de fondo: {ruta_imagen}")
            self.master.configure(bg='#f0e6d2')  # Un color beige claro como alternativa
            self.canvas = tk.Canvas(self.master, width=ancho_ventana, height=alto_ventana - altura_barra_tareas, bg='#f0e6d2')
            self.canvas.pack(fill=tk.BOTH, expand=True)

    def crear_barra_tareas(self):
        altura_barra = 50
        self.barra_tareas = tk.Frame(self.master, bg='#e6d8cc', height=altura_barra)  # Color beige claro
        self.barra_tareas.place(x=0, y=self.master.winfo_height() - altura_barra, 
                                relwidth=1, height=altura_barra)

        # Botón de inicio con huella de gato
        imagen_huella = self.cargar_imagen("icono_inicio.png", (40, 40))
        boton_inicio = tk.Button(self.barra_tareas, image=imagen_huella, command=self.mostrar_menu_inicio, bg='#e6d8cc', bd=0)
        boton_inicio.image = imagen_huella
        boton_inicio.pack(side=tk.LEFT, padx=5, pady=5)

        self.reloj = tk.Label(self.barra_tareas, bg='#e6d8cc', font=("Arial", 12))
        self.reloj.pack(side=tk.RIGHT, padx=10)
        self.actualizar_reloj()

        self.barra_tareas.lift()

    # Creamos la funcion agregar y quitar el icono de la barra de tareas
    def agregar_a_barra_tareas(self, nombre_app, comando_toggle, ruta_icono, nombre_mostrado=None):
        """
        Agrega un icono a la barra de tareas.
        
        Args:
            nombre_app: Identificador único de la aplicación
            comando_toggle: Función a ejecutar cuando se hace clic en el icono
            ruta_icono: Ruta al archivo de icono
            nombre_mostrado: Nombre a mostrar en la barra de tareas (opcional)
        """
        if nombre_app not in self.iconos_barra_tareas:
            icono = self.cargar_imagen(ruta_icono, (40, 40))
            if icono:
                boton = tk.Button(self.barra_tareas, image=icono, command=comando_toggle, bg='#e6d8cc', bd=0)
                boton.image = icono
                
                # Agregar tooltip con el nombre mostrado si está disponible
                if nombre_mostrado:
                    self.crear_tooltip(boton, nombre_mostrado)
                    
                boton.pack(side=tk.LEFT, padx=5, pady=5)
                self.iconos_barra_tareas[nombre_app] = boton
            else:
                print(f"No se pudo cargar el icono para {nombre_app}")
                
    def crear_tooltip(self, widget, texto):
        """
        Crea un tooltip para mostrar el nombre de la aplicación al pasar el mouse.
        """
        def mostrar_tooltip(event):
            tooltip = tk.Toplevel()
            tooltip.wm_overrideredirect(True)
            tooltip.wm_geometry(f"+{event.x_root+10}+{event.y_root+10}")
            
            label = tk.Label(tooltip, text=texto, bg='#ffffe0', relief='solid', borderwidth=1)
            label.pack()
            
            def ocultar_tooltip():
                tooltip.destroy()
            
            widget.tooltip = tooltip
            widget.bind('<Leave>', lambda e: ocultar_tooltip())
            tooltip.bind('<Leave>', lambda e: ocultar_tooltip())
        
        widget.bind('<Enter>', mostrar_tooltip)

    def quitar_de_barra_tareas(self, nombre_app):
        if nombre_app in self.iconos_barra_tareas:
            self.iconos_barra_tareas[nombre_app].destroy()
            del self.iconos_barra_tareas[nombre_app]

    def crear_iconos_escritorio(self):
        try:
            iconos = [
                ("Documentos", 0, 0, "icono_documentos.png", self.controlador.abrir_documentos),
                ("Papelera", 0, 1, "icono_papelera.png", self.controlador.abrir_papelera),
                ("Editor de Texto", 1, 0, "icono_editor_de_texto.png", self.controlador.abrir_editor_texto),
                ("Calculadora", 1, 1, "icono_calculadora.png", self.controlador.abrir_calculadora),
                # Añadimos el icono del admin de tareas
                ("Administrador", 2, 0, "icono_administrador_tareas.png", self.controlador.abrir_administrador_tareas)
            ]
        
            for icono in iconos:
                self.crear_icono_escritorio(*icono)
        except Exception as e:
            print(f"Error al crear iconos del escritorio: {e}")

    def crear_icono_escritorio(self, texto, fila, columna, imagen, comando=None):
        imagen_icono = self.cargar_imagen(imagen, (64, 64))
        if imagen_icono:
            boton = tk.Button(self.canvas, image=imagen_icono, text=texto, compound=tk.TOP, command=comando, bg='#f0e6d2', bd=0)
            boton.image = imagen_icono
            x = 50 + columna * 150
            y = 50 + fila * 120
            self.canvas.create_window(x, y, window=boton, anchor='nw')

            # Efecto hover
            boton.bind("<Enter>", lambda e: boton.config(bg='#e6d8cc'))
            boton.bind("<Leave>", lambda e: boton.config(bg='#f0e6d2'))
        else:
            print(f"No se pudo crear el icono para {texto}")

    def crear_etiqueta_usuario(self):
        frame_usuario = tk.Frame(self.master, bg='#f0e6d2')
        frame_usuario.place(relx=1.0, rely=0, anchor="ne", x=-10, y=10)

        avatar_usuario = self.cargar_imagen("icono_usuario.png", (50, 50))
        label_avatar = tk.Label(frame_usuario, image=avatar_usuario, bg='#f0e6d2')
        label_avatar.image = avatar_usuario
        label_avatar.pack(side=tk.LEFT, padx=(0, 5))

        etiqueta_usuario = tk.Label(frame_usuario, text=f"{self.controlador.usuario_actual.tipo}", 
                                    bg='#f0e6d2', fg='black', font=("Arial", 10, "bold"))
        etiqueta_usuario.pack(side=tk.LEFT)

        frame_usuario.lift()

    def mostrar_menu_inicio(self):
        if self.menu_inicio_abierto:
            self.menu_inicio.destroy()
            self.menu_inicio_abierto = False
        else:
            self.menu_inicio = tk.Toplevel(self.master)
            self.menu_inicio.geometry(f"200x300+0+{self.master.winfo_height() - 350}")
            self.menu_inicio.overrideredirect(True)
            self.menu_inicio.configure(bg='#e6d8cc')

            logo_menu = self.cargar_imagen("icono_inicio.png", (64, 64))
            tk.Label(self.menu_inicio, image=logo_menu, bg='#e6d8cc').pack(pady=10)
            self.menu_inicio.logo = logo_menu

            botones = [
                ("Cerrar Sesión", "icono_cerrar_sesion.png", self.controlador.cerrar_sesion),
                ("Apagar", "icono_apagar.png", self.controlador.confirmar_apagado)
            ]

            for texto, imagen, comando in botones:
                icono = self.cargar_imagen(imagen, (40, 40))
                boton = tk.Button(self.menu_inicio, text=texto, image=icono, compound=tk.LEFT, 
                                  command=comando, width=180, bg='#e6d8cc', bd=0)
                boton.image = icono
                boton.pack(pady=5)

            self.menu_inicio_abierto = True

            def cerrar_menu_si_clic_fuera(event):
                if event.widget == self.menu_inicio:
                    self.mostrar_menu_inicio()

            self.menu_inicio.bind("<Button-1>", cerrar_menu_si_clic_fuera)

    def cargar_imagen(self, nombre_archivo, tamaño):
        ruta_imagen = os.path.join(self.ruta_recursos, nombre_archivo)
        if not os.path.exists(ruta_imagen):
            print(f"Imagen no encontrada: {ruta_imagen}")
            return None
        try:
            imagen = Image.open(ruta_imagen)
            imagen = imagen.resize(tamaño, Image.LANCZOS)
            return ImageTk.PhotoImage(imagen)
        except Exception as e:
            print(f"Error al cargar la imagen {ruta_imagen}: {e}")
            return None

    def actualizar_reloj(self):
        if self.reloj and self.reloj.winfo_exists():
            hora_actual = time.strftime('%H:%M:%S')
            self.reloj.config(text=hora_actual)
            self.reloj_after_id = self.master.after(1000, self.actualizar_reloj)
        else:
            self.reloj_after_id = None

    def limpiar(self):
        if self.reloj_after_id:
            self.master.after_cancel(self.reloj_after_id)
            self.reloj_after_id = None
        for widget in self.master.winfo_children():
            widget.destroy()
        