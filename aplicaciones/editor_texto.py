from .aplicacion import Aplicacion
import tkinter as tk
from tkinter import messagebox, simpledialog

class AplicacionTexto(Aplicacion):
    def __init__(self, master, controlador, cerrar_callback, minimizar_callback, nombre_archivo=None):
        super().__init__(master, controlador, cerrar_callback, minimizar_callback, "Editor de Texto")
        self.geometry("400x300")
        self.resizable(False, False)
        self.nombre_archivo_actual = nombre_archivo
        self.usuario_actual = self.controlador.usuario_actual.tipo
        self.crear_widgets()
        
        if nombre_archivo:
            self.logger.info(f"Cargando archivo: {nombre_archivo}")
            self.cargar_archivo(nombre_archivo)

    def crear_widgets(self):
        self.configure(bg='#FFF0F5')
        self.frame_principal.configure(bg='#FFF0F5')

        self.area_texto = tk.Text(self.frame_principal, wrap=tk.WORD, bg='#FFFFFF', fg='#333333', font=('Arial', 12))
        self.area_texto.pack(expand=True, fill='both', padx=10, pady=10)
        
        menubar = tk.Menu(self)
        self.config(menu=menubar)
        
        menu_archivo = tk.Menu(menubar, tearoff=0, bg='#FFF0F5', fg='#333333')
        menubar.add_cascade(label="Archivo", menu=menu_archivo)
        menu_archivo.add_command(label="Nuevo 🐱", command=self.nuevo_archivo)
        menu_archivo.add_command(label="Abrir 📂", command=self.abrir_archivo)
        menu_archivo.add_command(label="Guardar 💾", command=self.guardar_archivo)
        menu_archivo.add_command(label="Guardar como 💾➕", command=self.guardar_como)
        menu_archivo.add_separator()

    def nuevo_archivo(self):
        self.logger.info("Creando nuevo archivo")
        self.area_texto.delete(1.0, tk.END)
        self.nombre_archivo_actual = None
        self.title("Editor de Texto - Nuevo archivo")

    def abrir_archivo(self):
        self.logger.info("Intentando abrir archivo")
        archivos = self.controlador.file_system.list_documents()
        if not archivos:
            self.logger.warning("No hay archivos guardados para este usuario")
            self.controlador.mostrar_mensaje_emergente("Abrir archivo", "No hay archivos guardados para este usuario.")
            return
        
        archivo_seleccionado = self.controlador.mostrar_dialogo_entrada(
            "Abrir archivo",
            "Seleccione un archivo:",
            list(archivos.keys())[0] if archivos else ""
        )
        
        if archivo_seleccionado:
            self.cargar_archivo(archivo_seleccionado)

    def cargar_archivo(self, nombre_archivo):
        try:
            with open(f"users/{self.usuario_actual}/documentos/textos/{nombre_archivo}", 'r', encoding='utf-8') as f:
                contenido = f.read()
            self.area_texto.delete(1.0, tk.END)
            self.area_texto.insert(tk.END, contenido)
            self.nombre_archivo_actual = nombre_archivo
            self.title(f"Editor de Texto - {nombre_archivo}")
            self.logger.info(f"Archivo cargado exitosamente: {nombre_archivo}")
        except Exception as e:
            self.logger.error(f"Error al cargar el archivo: {e}")
            self.controlador.mostrar_mensaje_emergente(
                "Error",
                f"No se pudo cargar el archivo {nombre_archivo}"
            )

    def guardar_archivo(self):
        if self.nombre_archivo_actual:
            self.logger.info(f"Guardando archivo: {self.nombre_archivo_actual}")
            contenido = self.area_texto.get(1.0, tk.END)
            if self.controlador.file_system.save_text_document(self.nombre_archivo_actual, contenido):
                self.controlador.mostrar_mensaje_emergente(
                    "Guardado",
                    f"El archivo {self.nombre_archivo_actual} se ha guardado correctamente."
                )
            else:
                self.controlador.mostrar_mensaje_emergente(
                    "Error",
                    f"No se pudo guardar el archivo {self.nombre_archivo_actual}"
                )
        else:
            self.logger.info("Guardando como nuevo archivo")
            self.guardar_como()

    def guardar_como(self):
        self.logger.info("Guardando archivo con nuevo nombre")
        nombre_archivo = self.controlador.mostrar_dialogo_entrada(
            "Guardar archivo",
            "Nombre del archivo:"
        )
        
        if nombre_archivo:
            contenido = self.area_texto.get(1.0, tk.END)
            if self.controlador.file_system.save_text_document(nombre_archivo, contenido):
                self.nombre_archivo_actual = nombre_archivo
                self.title(f"Editor de Texto - {nombre_archivo}")
                self.controlador.mostrar_mensaje_emergente(
                    "Guardado",
                    f"El archivo {nombre_archivo} se ha guardado correctamente."
                )
            else:
                self.controlador.mostrar_mensaje_emergente(
                    "Error", 
                    f"No se pudo guardar el archivo {nombre_archivo}"
                )
        else:
            self.logger.warning("Operación 'Guardar como' cancelada por el usuario")