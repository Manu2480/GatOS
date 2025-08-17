# Importamos las herramientas necesarias para crear nuestra ventana de inicio
import tkinter as tk  # Esta es la biblioteca principal para crear interfaces gráficas
from tkinter import ttk  # Esta nos da acceso a widgets más modernos, como la barra de progreso
#from PIL import Image, ImageTk  # Estas nos permiten trabajar con imágenes, aunque no se usan en este código en esta versión ya que se sigue optando por usar el emojy de logo
import logging

# Definimos nuestra "ventana de inicio", que es como la pantalla que ves cuando enciendes tu computadora
class VentanaInicio:
    # Esta función se ejecuta cuando creamos una nueva VentanaInicio
    def __init__(self, maestro, controlador):
        self.maestro = maestro  # El "maestro" es la ventana principal de la aplicación
        self.controlador = controlador  # El "controlador" maneja la lógica de la aplicación
        self.logo = "🐱"  # Este es el logo de GatOS, un emoticono de gato
    
    # Esta función crea y muestra todos los elementos en la ventana de inicio
    def mostrar(self):
        # Configuramos el color de fondo de la ventana a negro
        self.maestro.configure(bg='black')
        
        # Creamos y mostramos el logo (el emoticono de gato)
        self.etiqueta_logo = tk.Label(self.maestro, text=self.logo, font=("Arial", 72), fg="white", bg="black")
        self.etiqueta_logo.pack(expand=True)# Ocupa todo el espacio disponible.
        
        # Creamos y mostramos el texto "Iniciando GatOS..."
        self.etiqueta_inicio = tk.Label(self.maestro, text="Iniciando GatOS...", font=("Arial", 24), fg="white", bg="black")
        self.etiqueta_inicio.pack(expand=True)# Ocupa todo el espacio disponible.
        
        # Creamos y mostramos una barra de progreso
        self.progreso = ttk.Progressbar(self.maestro, orient="horizontal", length=300, mode="determinate")
        self.progreso.pack(expand=True)
        
        # Iniciamos la actualización de la barra de progreso, Simula las de interrupciones vistas en clase
        self.maestro.after(100, self.actualizar_progreso)
    
    # Esta función actualiza la barra de progreso
    def actualizar_progreso(self):
        if self.progreso['value'] < 100:
            # Si la barra no está llena, la incrementamos un poco
            self.progreso['value'] += 1
            # Y programamos la próxima actualización en 50 milisegundos
            self.maestro.after(50, self.actualizar_progreso)
        else:
            # Si la barra está llena, limpiamos la ventana y pasamos a la selección de usuario
            self.limpiar()
            self.controlador.mostrar_seleccion_usuario()
    
    # Esta función limpia todos los elementos de la ventana
    def limpiar(self):
        for widget in self.maestro.winfo_children():
            widget.destroy()