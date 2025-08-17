# Importamos las herramientas necesarias para crear nuestra ventana de apagado
import tkinter as tk  # Esta es la biblioteca principal para crear interfaces gráficas
from tkinter import ttk  # Esta nos da acceso a widgets más modernos, como la barra de progreso
import logging

# Definimos nuestra "ventana de apagado", que es como la pantalla que ves cuando apagas tu computadora
class VentanaApagar:
    # Esta función se ejecuta cuando creamos una nueva VentanaApagar
    def __init__(self, maestro, controlador):
        self.maestro = maestro  # El "maestro" es la ventana principal de la aplicación
        self.controlador = controlador  # El "controlador" maneja la lógica de la aplicación
        self.logo = "🐱"  # Este es el logo de GatOS, un emoticono de gato
    
    # Esta función crea y muestra todos los elementos en la ventana de apagado
    def mostrar(self):
        # Configuramos el color de fondo de la ventana a negro
        self.maestro.configure(bg='black')
        
        # Creamos y mostramos el logo (el emoticono de gato), (Se espera que en un futuro sea una imagen personalizada)
        self.etiqueta_logo = tk.Label(self.maestro, text=self.logo, font=("Arial", 72), fg="white", bg="black")
        self.etiqueta_logo.pack(expand=True)
        
        # Creamos y mostramos el nombre del sistema operativo "GatOS"
        self.etiqueta_nombre = tk.Label(self.maestro, text="GatOS", font=("Arial", 36), fg="white", bg="black")
        self.etiqueta_nombre.pack(expand=True)
        
        # Creamos y mostramos el texto "Apagando el sistema..."
        self.etiqueta_despedida = tk.Label(self.maestro, text="Apagando el sistema...", font=("Arial", 24), fg="white", bg="black")
        self.etiqueta_despedida.pack(expand=True)
        
        # Creamos y mostramos una barra de progreso
        self.progreso = ttk.Progressbar(self.maestro, orient="horizontal", length=300, mode="determinate")
        self.progreso.pack(expand=True)
        
        # Iniciamos la actualización de la barra de progreso
        self.maestro.after(100, self.actualizar_progreso)
    
    # Esta función actualiza la barra de progreso
    def actualizar_progreso(self):
        if self.progreso['value'] < 100:
            # Si la barra no está llena, la incrementamos un poco
            self.progreso['value'] += 1
            # Y programamos la próxima actualización en 50 milisegundos
            self.maestro.after(50, self.actualizar_progreso)
        else:
            # Si la barra está llena, limpiamos la ventana y cerramos la aplicación
            self.limpiar()
            self.controlador.cerrar_sistema_operativo()
    
    # Esta función limpia todos los elementos de la ventana
    def limpiar(self):
        for widget in self.maestro.winfo_children():
            widget.destroy()