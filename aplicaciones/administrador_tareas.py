from .aplicacion import Aplicacion
import tkinter as tk
from tkinter import ttk

class AdministradorTareas(Aplicacion):
    def __init__(self, master, controlador, cerrar_callback, minimizar_callback):
        super().__init__(master, controlador, cerrar_callback, minimizar_callback, "Administrador de Tareas")
        self.geometry("600x400")
        self.resizable(True, True)
        self.crear_widgets()
        #self.after(1000, self.actualizar_periodicamente)  # Actualiza cada segundo para que se muestren los estados correctamente

    def crear_widgets(self):
        
        # Configurar el fondo del frame principal
        self.frame_principal.configure(bg='#FFF0F5')
        
        style = ttk.Style()
        style.theme_use('default')
        style.configure('AdministradorTareas.Treeview', background='white', fieldbackground='white', foreground='black')
        style.configure('AdministradorTareas.Treeview.Heading', font=('Arial', 10, 'bold'))
        style.configure('AdministradorTareas.TButton', font=('Arial', 10))
        
        self.tree = ttk.Treeview(self.frame_principal, columns=('Nombre', 'Estado', 'Tipo'), style='Treeview', show='headings')
        self.tree.heading('Nombre', text='Nombre')
        self.tree.heading('Estado', text='Estado')
        self.tree.heading('Tipo', text='Tipo')
        self.tree.pack(expand=True, fill='both')

        self.boton_cerrar = tk.Button(self.frame_principal, text="Terminar proceso 🙀", command=self.cerrar_proceso, bg='#FFB3BA', fg='#333333')
        self.boton_cerrar.pack(pady=10)

    def actualizar_lista(self, procesos):
        self.tree.delete(*self.tree.get_children())
        for proceso in procesos:
            self.tree.insert('', 'end', values=(proceso['nombre'], proceso['estado'], proceso['tipo']))

    def cerrar_proceso(self):
        seleccion = self.tree.selection()
        if seleccion:
            item = self.tree.item(seleccion[0])
            nombre_proceso = item['values'][0]
            self.controlador.cerrar_proceso_desde_administrador(nombre_proceso)

"""def actualizar_periodicamente(self):
        self.controlador.actualizar_administrador_tareas()
        self.after(1000, self.actualizar_periodicamente)  # Programa la próxima actualización"""