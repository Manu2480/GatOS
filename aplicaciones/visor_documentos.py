from .aplicacion import Aplicacion
import tkinter as tk
from tkinter import ttk
from pathlib import Path
import os
from datetime import datetime

from configuraciones.observer import FileSystemSubject

class VisorDocumentos(Aplicacion, FileSystemSubject):
    def __init__(self, master, controlador, cerrar_callback, minimizar_callback):
        super().__init__(master, controlador, cerrar_callback, minimizar_callback, "Documentos")
        
        # Registrar como observador
        self.controlador.file_system.agregar_observador(self)
        
        self.geometry("700x500")
        self.resizable(True, True)
        self.usuario_actual = self.controlador.usuario_actual.tipo
        self.ruta_actual = self.controlador.file_system.base_path
        self.crear_widgets()
        self.cargar_estructura()

    def crear_widgets(self):
        # Configuración del frame principal
        self.configure(bg='#FFF0F5')
        self.frame_principal.configure(bg='#FFF0F5')

        # Frame superior para la barra de navegación
        self.frame_nav = tk.Frame(self.frame_principal, bg='#FFF0F5')
        self.frame_nav.pack(fill=tk.X, padx=5, pady=2)

        # Botón de retroceso
        self.btn_atras = tk.Button(
            self.frame_nav,
            text="↩ Atrás",
            command=self.ir_atras,
            bg='#BAFFC9',
            fg='#333333'
        )
        self.btn_atras.pack(side=tk.LEFT, padx=2)

        # Etiqueta para mostrar la ruta actual
        self.lbl_ruta = tk.Label(
            self.frame_nav,
            text="/",
            bg='#FFF0F5',
            anchor='w'
        )
        self.lbl_ruta.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

        # Configuración de estilos para el Treeview
        style = ttk.Style()
        style.configure('Treeview', 
                       background='#FFF0F5',
                       fieldbackground='#FFF0F5', 
                       foreground='#333333')
        style.configure('Treeview.Heading', font=('Arial', 10, 'bold'))

        # Crear el Treeview con columnas actualizadas
        self.tree = ttk.Treeview(
            self.frame_principal,
            columns=('Nombre', 'Tipo', 'Tamaño', 'Última modificación'),
            style='Treeview',
            show='headings'
        )
        
        # Configurar las columnas
        self.tree.heading('Nombre', text='Nombre')
        self.tree.heading('Tipo', text='Tipo')
        self.tree.heading('Tamaño', text='Tamaño')
        self.tree.heading('Última modificación', text='Última modificación')
        
        # Ajustar el ancho de las columnas
        self.tree.column('Nombre', width=250)
        self.tree.column('Tipo', width=100)
        self.tree.column('Tamaño', width=100)
        self.tree.column('Última modificación', width=200)

        # Scrollbars
        scrollbar_y = ttk.Scrollbar(self.frame_principal, orient="vertical", command=self.tree.yview)
        scrollbar_x = ttk.Scrollbar(self.frame_principal, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)

        # Frame para botones
        self.frame_botones = tk.Frame(self.frame_principal, bg='#FFF0F5')
        
        # Botones actualizados
        self.boton_abrir = tk.Button(
            self.frame_botones,
            text="Abrir 📄",
            command=self.abrir_elemento,
            bg='#BAFFC9',
            fg='#333333'
        )
        
        self.boton_eliminar = tk.Button(
            self.frame_botones,
            text="Eliminar 🗑️",
            command=self.eliminar_archivo,
            bg='#FFB3BA',
            fg='#333333'
        )

        # Empaquetado de widgets
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.tree.pack(side=tk.TOP, padx=10, pady=5, fill=tk.BOTH, expand=True)
        
        self.frame_botones.pack(fill=tk.X, padx=10, pady=5)
        self.boton_abrir.pack(side=tk.LEFT, padx=5, pady=5)
        self.boton_eliminar.pack(side=tk.LEFT, padx=5, pady=5)

        # Vincular eventos
        self.tree.bind('<Double-1>', lambda e: self.abrir_elemento())
        self.tree.bind('<Return>', lambda e: self.abrir_elemento())

    def cargar_estructura(self):
        """Carga la estructura de archivos y carpetas de la ruta actual"""
        # Limpiar el árbol
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Actualizar la etiqueta de ruta
        ruta_relativa = str(self.ruta_actual.relative_to(self.controlador.file_system.base_path))
        self.lbl_ruta.config(text=f"/{ruta_relativa}")

        try:
            elementos_encontrados = False
            
            # Primero listar directorios
            for elemento in sorted(self.ruta_actual.iterdir()):
                if elemento.is_dir() and not elemento.name.startswith('.'):
                    # No mostrar la carpeta papelera
                    if elemento.name == 'papelera':
                        continue
                    
                    # Contar elementos reales en el directorio (excluyendo .json y archivos ocultos)
                    num_elementos = len([x for x in elemento.iterdir() 
                                      if not x.name.startswith('.') and not x.name.endswith('.json')])
                    if num_elementos > 0 or elemento.name not in ['textos']:
                        elementos_encontrados = True
                        self.tree.insert('', 'end', values=(
                            elemento.name,
                            "Carpeta",
                            f"{num_elementos} elementos",
                            self.obtener_fecha_modificacion(elemento)
                        ))

            # Luego listar archivos
            if self.ruta_actual.name == "textos":
                # Usar el índice JSON para archivos de texto
                documentos = self.controlador.cargar_archivos()
                if documentos:  # Verificar si hay documentos
                    for nombre, info in documentos.items():
                        elementos_encontrados = True
                        self.tree.insert('', 'end', values=(
                            nombre,
                            info.get('type', 'Texto'),
                            f"{info.get('size', 0)} caracteres",
                            info.get('last_modified', '-')
                        ))
            else:
                # Listar archivos normales
                for elemento in sorted(self.ruta_actual.iterdir()):
                    if elemento.is_file() and not elemento.name.startswith('.') and not elemento.name.endswith('.json'):
                        elementos_encontrados = True
                        self.tree.insert('', 'end', values=(
                            elemento.name,
                            self.obtener_tipo_archivo(elemento),
                            self.obtener_tamaño(elemento),
                            self.obtener_fecha_modificacion(elemento)
                        ))

            # Si no se encontraron elementos, mostrar mensaje
            if not elementos_encontrados:
                self.tree.insert('', 'end', values=(
                    'No hay archivos',
                    '-',
                    '-',
                    '-'
                ))

        except Exception as e:
            print(f"Error al cargar la estructura: {e}")
            self.tree.insert('', 'end', values=(
                'Error al cargar archivos',
                '-',
                '-',
                '-'
            ))
            
    def actualizar(self, tipo_cambio: str, archivo: str = None):
        """Implementación del método de FileSystemObserver"""
        self.cargar_estructura()

    def ir_atras(self):
        """Navega al directorio padre"""
        if str(self.ruta_actual) != str(self.controlador.file_system.base_path):
            self.ruta_actual = self.ruta_actual.parent
            self.cargar_estructura()

    def abrir_elemento(self):
        """Abre el elemento seleccionado (archivo o carpeta)"""
        seleccion = self.tree.selection()
        if not seleccion:
            return

        item = self.tree.item(seleccion[0])
        nombre = item['values'][0]
        tipo = item['values'][1]

        # Si es una carpeta, navegar a ella
        if tipo == "Carpeta":
            self.ruta_actual = self.ruta_actual / nombre
            self.cargar_estructura()
            return

        # Si estamos en la carpeta de textos o es un archivo de texto
        if self.ruta_actual.name == "textos" or tipo == "Texto":
            self.logger.info(f"Intentando abrir archivo de texto: {nombre}")
            # Abrir archivo de texto en el editor
            self.controlador.abrir_editor_texto(nombre)
            return

        # Para otros tipos de archivos
        self.controlador.mostrar_mensaje_emergente(
            "Información",
            f"Visualización de archivos {tipo} aún no implementada",
            tipo="info"
        )

    def obtener_tipo_archivo(self, ruta):
        """Determina el tipo de archivo basado en su extensión"""
        extension = ruta.suffix.lower()
        tipos = {
            '.txt': 'Texto',
            '.jpg': 'Imagen',
            '.jpeg': 'Imagen',
            '.png': 'Imagen',
            '.mp3': 'Audio',
            '.wav': 'Audio',
            '.mp4': 'Video',
            '.avi': 'Video'
        }
        return tipos.get(extension, 'Desconocido')

    def obtener_tamaño(self, ruta):
        """Obtiene el tamaño del archivo en un formato legible"""
        try:
            tamaño = ruta.stat().st_size
            for unidad in ['B', 'KB', 'MB', 'GB']:
                if tamaño < 1024:
                    return f"{tamaño:.1f} {unidad}"
                tamaño /= 1024
            return f"{tamaño:.1f} TB"
        except:
            return "0 B"

    def contar_elementos(self, ruta):
        """Cuenta el número de elementos en un directorio, excluyendo archivos ocultos y .json"""
        try:
            elementos = [x for x in ruta.iterdir() 
                        if not x.name.startswith('.') and not x.name.endswith('.json')]
            return f"{len(elementos)} elementos"
        except:
            return "0 elementos"

    def obtener_fecha_modificacion(self, ruta):
        """Obtiene la fecha de última modificación del elemento"""
        try:
            return datetime.fromtimestamp(ruta.stat().st_mtime).strftime('%Y-%m-%d %H:%M:%S')
        except:
            return "-"
        
    def eliminar_archivo(self):
        """Mueve el archivo seleccionado a la papelera"""
        seleccion = self.tree.selection()
        if not seleccion:
            self.controlador.mostrar_mensaje_emergente(
                "Aviso",
                "Por favor, seleccione un archivo para eliminar",
                tipo="warning"
            )
            return
            
        item = self.tree.item(seleccion[0])
        nombre_archivo = item['values'][0]
        
        if nombre_archivo == 'No hay archivos':
            return
            
        confirmacion = self.controlador.mostrar_mensaje_emergente(
            "Confirmar eliminación",
            f"¿Está seguro de enviar '{nombre_archivo}' a la papelera?",
            tipo="yesno"
        )
        
        if confirmacion:
            if self.controlador.enviar_a_papelera(nombre_archivo):
                self.controlador.mostrar_mensaje_emergente(
                    "Éxito",
                    f"Archivo '{nombre_archivo}' enviado a la papelera",
                    tipo="info"
                )
                self.cargar_estructura()  # Cambiado de cargar_archivos() a cargar_estructura()
            else:
                self.controlador.mostrar_mensaje_emergente(
                    "Error",
                    f"No se pudo enviar el archivo '{nombre_archivo}' a la papelera",
                    tipo="error"
                )