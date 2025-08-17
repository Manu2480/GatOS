from .aplicacion import Aplicacion
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
import json
import os
from datetime import datetime

from configuraciones.observer import FileSystemSubject

class Papelera(Aplicacion, FileSystemSubject):
    def __init__(self, master, controlador, cerrar_callback, minimizar_callback):
        super().__init__(master, controlador, cerrar_callback, minimizar_callback, "Papelera")
        
        # Registrar como observador
        self.controlador.file_system.agregar_observador(self)
        
        self.geometry("400x300")
        self.resizable(False, False)
        self.usuario_actual = self.controlador.usuario_actual.tipo
        self.crear_widgets()
        self.cargar_archivos()

    def crear_widgets(self):
        self.configure(bg='#FFF0F5')
        self.frame_principal.configure(bg='#FFF0F5')

        # Estilo para los widgets
        style = ttk.Style()
        style.configure('Treeview', background='#FFF0F5', fieldbackground='#FFF0F5', foreground='#333333')
        style.configure('Treeview.Heading', font=('Arial', 10, 'bold'))
        style.configure('TButton', font=('Arial', 10), background='#BAFFC9')

        # Crear Treeview con columnas adicionales para mostrar más información
        self.tree_papelera = ttk.Treeview(
            self.frame_principal, 
            columns=('Nombre', 'Tipo', 'Tamaño', 'Fecha de eliminación'),
            style='Treeview',
            show='headings'
        )
        
        # Configurar las columnas
        self.tree_papelera.heading('Nombre', text='Nombre')
        self.tree_papelera.heading('Tipo', text='Tipo')
        self.tree_papelera.heading('Tamaño', text='Tamaño')
        self.tree_papelera.heading('Fecha de eliminación', text='Eliminado')
        
        # Configurar el ancho de las columnas
        self.tree_papelera.column('Nombre', width=100)
        self.tree_papelera.column('Tipo', width=70)
        self.tree_papelera.column('Tamaño', width=80)
        self.tree_papelera.column('Fecha de eliminación', width=120)

        self.tree_papelera.pack(expand=True, fill='both', padx=10, pady=10)

        # Frame para botones
        self.frame_botones = tk.Frame(self.frame_principal, bg='#FFF0F5')
        self.frame_botones.pack(fill='x', padx=10, pady=10)

        # Botones con emojis
        self.boton_restaurar = tk.Button(
            self.frame_botones,
            text="Restaurar 🐾",
            command=self.restaurar_archivo,
            bg='#BAFFC9',
            fg='#333333'
        )
        self.boton_restaurar.pack(side=tk.LEFT, padx=5, pady=5)

        self.boton_eliminar = tk.Button(
            self.frame_botones,
            text="Eliminar 🙀",
            command=self.eliminar_permanentemente,
            bg='#FFB3BA',
            fg='#333333'
        )
        self.boton_eliminar.pack(side=tk.LEFT, padx=5, pady=5)

    def cargar_archivos(self):
        """Carga los archivos de la papelera en el Treeview"""
        # Limpiar el árbol antes de cargar
        self.tree_papelera.delete(*self.tree_papelera.get_children())
        
        try:
            # Obtener la lista de archivos en la papelera usando FileSystemManager
            archivos_papelera = self.controlador.file_system.list_trash()
            
            for nombre, info in archivos_papelera.items():
                # Formatear la fecha para mostrarla de manera más amigable
                fecha = datetime.fromisoformat(info['deleted_at']).strftime('%d-%m-%Y %H:%M')
                
                self.tree_papelera.insert('', 'end', values=(
                    nombre,
                    info.get('type', 'Texto'),
                    f"{info['size']} caracteres",
                    fecha
                ))
                
        except Exception as e:
            print(f"Error al cargar archivos de la papelera: {e}")
            # Si hay un error o la papelera está vacía, mostrar un mensaje
            self.tree_papelera.insert('', 'end', values=(
                'La papelera está vacía',
                '-',
                '-',
                '-'
            ))

    def actualizar(self, tipo_cambio: str, archivo: str = None):
        """Implementación del método de FileSystemObserver"""
        self.cargar_archivos()

    def restaurar_archivo(self):
        """Restaura el archivo seleccionado desde la papelera"""
        seleccion = self.tree_papelera.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Por favor, seleccione un archivo para restaurar")
            return
            
        item = self.tree_papelera.item(seleccion[0])
        nombre_archivo = item['values'][0]
        
        if nombre_archivo == 'La papelera está vacía':
            return
            
        try:
            if self.controlador.file_system.restore_from_trash(nombre_archivo):
                messagebox.showinfo("Éxito", f"Archivo {nombre_archivo} restaurado exitosamente")
                # La actualización se maneja automáticamente por el observer
            else:
                messagebox.showerror("Error", f"No se pudo restaurar el archivo {nombre_archivo}")
        except Exception as e:
            messagebox.showerror("Error", f"Error al restaurar el archivo: {e}")

    def eliminar_permanentemente(self):
        """Elimina permanentemente el archivo seleccionado"""
        seleccion = self.tree_papelera.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Por favor, seleccione un archivo para eliminar")
            return
            
        item = self.tree_papelera.item(seleccion[0])
        nombre_archivo = item['values'][0]
        
        if nombre_archivo == 'La papelera está vacía':
            return
            
        if messagebox.askyesno("Confirmar", 
                              f"¿Está seguro de eliminar permanentemente el archivo {nombre_archivo}?"):
            try:
                if self.controlador.file_system.delete_permanently(nombre_archivo):
                    messagebox.showinfo("Éxito", f"Archivo {nombre_archivo} eliminado permanentemente")
                    # La actualización se maneja automáticamente por el observer
                else:
                    messagebox.showerror("Error", f"No se pudo eliminar el archivo {nombre_archivo}")
            except Exception as e:
                messagebox.showerror("Error", f"Error al eliminar el archivo: {e}")