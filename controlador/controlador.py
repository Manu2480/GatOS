# Importamos las herramientas necesarias de tkinter
from tkinter import simpledialog, messagebox #En tkinter, las clases simpledialog y messagebox son módulos que proporcionan cuadros de diálogo predefinidos para interactuar con el usuario.
import tkinter as tk
from tkinter import Toplevel 
import json
import os
from datetime import datetime

# Importamos las clases de las vistas principales
from modelo.usuario import Usuario
from vista.ventana_inicio import VentanaInicio
from vista.ventana_usuarios import VentanaUsuarios
from vista.ventana_escritorio import VentanaEscritorio
from vista.ventana_apagar import VentanaApagar

# Importamos las clases de las aplicaciones
from aplicaciones.calculadora import Calculadora
from aplicaciones.editor_texto import AplicacionTexto  
from aplicaciones.visor_documentos import VisorDocumentos
from aplicaciones.papelera import Papelera
from aplicaciones.administrador_tareas import AdministradorTareas

from configuraciones.file_system import FileSystem


import logging

# Esta es nuestra clase principal que controla todo el sistema
class Controlador:
    
    # Esta función se ejecuta cuando creamos un nuevo Controlador
    def __init__(self, maestro):
        
        self.logger = logging.getLogger(__name__)
        self.logger.info("Inicializando Controlador")
        
         # Inicializamos la lista de procesos
        self.procesos = []
        
        # Guardamos la ventana principal
        self.maestro = maestro
        # Hacemos que la ventana ocupe toda la pantalla
        self.maestro.attributes('-fullscreen', True)
        # Inicialmente no hay ningún usuario conectado
        self.usuario_actual = None
        # Establecemos una contraseña para el administrador
        self.admin_password = "admin123"
        
        # Creamos todas las ventanas que vamos a usar
        self.ventana_inicio = VentanaInicio(self.maestro, self)
        self.ventana_usuarios = VentanaUsuarios(self.maestro, self)
        self.ventana_escritorio = VentanaEscritorio(self.maestro, self)
        self.ventana_apagar = VentanaApagar(self.maestro, self)
        
        # Lista de aplicaciones que se abrirar desde venta_escritorio
        self.aplicaciones = {
            "Calculadora": Calculadora,
            "Editor de Texto": AplicacionTexto,
            "Documentos": VisorDocumentos,
            "Papelera": Papelera,
            "Administrador de Tareas" : AdministradorTareas
        }
        
        #Agregamos un diccionario para manejar los iconos:
        # Modificamos cómo se define la ruta de recursos
        self.ruta_recursos = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'recursos'))
        print(f"Ruta de recursos: {self.ruta_recursos}")  # Para depuración
        
        self.iconos = {
            "Calculadora": "icono_calculadora.png",
            "Editor de Texto": "icono_editor_de_texto.png",
            "Documentos": "icono_documentos.png",
            "Papelera": "icono_papelera.png",
            "Usuario": "icono_usuario.png",
            "Inicio": "icono_inicio.png",
            "Administrador de Tareas" : "icono_administrador_tareas.png"
        }
        
        # Inicializamos los procesos del sistema
        self.inicializar_procesos_sistema()
        
        # Añadimos
        self.file_system = None
        
        """
        Estos cambios resuelven el problema de que el editor de texto no se abra para usuarios subsiguientes. Cada usuario
        tendrá su propia instancia de cada aplicación, y estas instancias se manejarán correctamente al cambiar de usuario.
        """
         # Modificamos la estructura para manejar múltiples instancias del editor
        self.instancias_por_usuario = {}
        
        # Agregamos un diccionario específico para las instancias del editor
        self.editores_texto = {}  # Para almacenar múltiples instancias del editor
               
        # Mostramos la ventana de inicio
        self.ventana_inicio.mostrar()
        self.logger.info("Controlador inicializado correctamente")
     
    # PARA MANEJO DE USUARIOS     
    def mostrar_seleccion_usuario(self):# Esta función muestra la pantalla para seleccionar usuario
        self.logger.info("Mostrando selección de usuario")
        self.ventana_usuarios.mostrar()
    
    def verificar_admin(self):# Esta función verifica si la contraseña del administrador es correcta
        self.logger.info("Verificando credenciales de administrador")
        # Pedimos la contraseña al usuario, y en pantalla el usuario solo podra ver * con show="*"
        password = simpledialog.askstring("Contraseña", "Ingrese la contraseña de administrador:", show='*')
        # Si la contraseña es correcta, iniciamos sesión como administrador
        if password == self.admin_password:
            self.logger.info("Credenciales de administrador correctas")
            self.seleccionar_usuario("Administrador")
        # Si no, mostramos un mensaje de error
        else:
            self.logger.warning("Intento fallido de inicio de sesión como administrador")
            # Mostramos en una ventana emergente un mensaje de error
            messagebox.showerror("Error", "Contraseña incorrecta")
    
    def seleccionar_usuario(self, tipo_usuario):
        self.logger.info(f"Seleccionando usuario: {tipo_usuario}")
        self.usuario_actual = Usuario(tipo_usuario)
        self.instancias_por_usuario[tipo_usuario] = {
            "Calculadora": {"instancia": None, "abierta": False, "minimizada": False},
            "Documentos": {"instancia": None, "abierta": False, "minimizada": False},
            "Papelera": {"instancia": None, "abierta": False, "minimizada": False},
            "Administrador de Tareas": {"instancia": None, "abierta": False, "minimizada": False}
        }
        # El Editor de Texto ya no se incluye en instancias_por_usuario
        self.editores_texto[tipo_usuario] = {}  # Inicializamos el diccionario para este usuario
        self.file_system = FileSystem(tipo_usuario)
        self.ventana_escritorio.mostrar()
        self.logger.info(f"Usuario {tipo_usuario} ha iniciado sesión")
    
    def cerrar_sesion(self):# Esta función cierra la sesión del usuario actual
        self.logger.info("Cerrando sesión del usuario actual")
        self.ventana_escritorio.limpiar()
        self.cerrar_todas_aplicaciones() # Añadimos para las apps
        self.usuario_actual = None
        self.mostrar_seleccion_usuario()
        self.procesos = []
        self.agregar_proceso("Reloj", "En ejecución", "Sistema")
        self.logger.info("Sesión cerrada correctamente")
      
     
    #El reloj es un proceso no una app en mi S.O
    def inicializar_procesos_sistema(self):
        self.agregar_proceso("Reloj", "En ejecución", "Sistema")
        
    # PARA LA IMPLEMENTACIÓN DEL ADMINISTRADOR DE TAREAS
    def abrir_administrador_tareas(self):
        self.abrir_aplicacion("Administrador de Tareas")
        self.actualizar_administrador_tareas()

    # Para que al cerrar una app desde el admin el estado se actualice en tiempo real
    # Modificar el método cerrar_proceso_desde_administrador para que su ventana emergente este encima
    def cerrar_proceso_desde_administrador(self, nombre_proceso):
        if nombre_proceso != "Reloj":
            self.cerrar_aplicacion(nombre_proceso)
            self.actualizar_estado_proceso(nombre_proceso, "Terminado")
            self.actualizar_administrador_tareas()
        else:
            self.mostrar_mensaje_emergente("Proceso no Válido", 
                                           "No cuentas con los permisos para realizar esa acción", 
                                           tipo="info")

    def actualizar_estado_proceso(self, nombre, nuevo_estado):
        for proceso in self.procesos:
            if proceso["nombre"] == nombre:
                proceso["estado"] = nuevo_estado
                break
        self.actualizar_administrador_tareas()

    def actualizar_administrador_tareas(self):
        if self.usuario_actual:
            app_info = self.instancias_por_usuario[self.usuario_actual.tipo].get("Administrador de Tareas")
            if app_info and app_info["instancia"]:
                app_info["instancia"].actualizar_lista(self.procesos)

    def agregar_proceso(self, nombre, estado, tipo):
        
        # En caso de que se abra una app que ya se habia abierto y cerrado, no vamos a añadirla nuevamente a la lista de procesos, solo le cambiamos el estado.
        for proceso in self.procesos:
            if proceso["nombre"] == nombre:
                proceso["estado"] = estado
                break
        else:
            self.procesos.append({"nombre": nombre, "estado": estado, "tipo": tipo})
        self.actualizar_administrador_tareas()  
     
    """
    Los métodos abrir_aplicacion, cerrar_aplicacion, minimizar_aplicacion, y toggle_aplicacion ahora manejan las aplicaciones 
    de forma genérica, reduciendo la duplicación de código.
    """
    
    """
    Modificamos algunas cosas de los metodos de las apps para asi poder implementar el admin de tarea
    con info en tiempo real
    """ 
     
    # METODOS GENERICOS PARA TODAS LAS APPS

    #Ahora ya no maneja emojis si no imagenes
    #Lo modificamos para que sea mas generico ya que implementamos herencia en las aplicaciones
    def abrir_aplicacion(self, nombre_app, *args):
        self.logger.info(f"Intentando abrir la aplicación: {nombre_app}")
        if self.usuario_actual:
            if nombre_app not in self.instancias_por_usuario[self.usuario_actual.tipo]:
                self.logger.error(f"La aplicación {nombre_app} no está inicializada para el usuario {self.usuario_actual.tipo}")
                return
            app_info = self.instancias_por_usuario[self.usuario_actual.tipo][nombre_app]
            if not app_info["abierta"]:
                self.logger.debug(f"Creando nueva instancia de {nombre_app}")
                app_info["abierta"] = True
                
                # Si hay argumentos adicionales, los pasamos a la aplicación
                if args:
                    app_info["instancia"] = self.aplicaciones[nombre_app](
                        self.maestro, 
                        self, 
                        lambda: self.cerrar_aplicacion(nombre_app),
                        lambda: self.minimizar_aplicacion(nombre_app),
                        args[0]  # Solo pasamos el primer argumento (nombre_archivo)
                    )
                else:
                    app_info["instancia"] = self.aplicaciones[nombre_app](
                        self.maestro, 
                        self, 
                        lambda: self.cerrar_aplicacion(nombre_app),
                        lambda: self.minimizar_aplicacion(nombre_app)
                    )
                    
                ruta_icono = self.obtener_ruta_icono(nombre_app)
                self.ventana_escritorio.agregar_a_barra_tareas(nombre_app, lambda: self.toggle_aplicacion(nombre_app), ruta_icono)
                self.logger.info(f"{nombre_app} abierta exitosamente")
                self.agregar_proceso(nombre_app, "En ejecución", "Aplicación")
            else:
                self.logger.debug(f"Alternando visibilidad de {nombre_app}")
                self.toggle_aplicacion(nombre_app)
        else:
            self.logger.warning("Intento de abrir aplicación sin usuario actual")

    def cerrar_aplicacion(self, nombre_app):
        self.logger.info(f"Cerrando aplicación: {nombre_app}")
        if self.usuario_actual:
            app_info = self.instancias_por_usuario[self.usuario_actual.tipo][nombre_app]
            if app_info["instancia"]:
                app_info["instancia"].destroy()  # Cambiado de .cerrar() a .destroy()
            app_info["abierta"] = False
            app_info["minimizada"] = False
            self.ventana_escritorio.quitar_de_barra_tareas(nombre_app)
            app_info["instancia"] = None
            self.logger.info(f"{nombre_app} cerrada correctamente")
            #Añadimos ese proceso al admin de tareas
            self.actualizar_estado_proceso(nombre_app, "Terminado")
        else:
            self.logger.warning(f"Intento de cerrar {nombre_app} sin usuario actual")
    
    # Obtenemos el icono para agregar a la barra de tareas
    def obtener_ruta_icono(self, nombre_app):
        icono = self.iconos.get(nombre_app, "icono_default.png")
        ruta_completa = os.path.join(self.ruta_recursos, icono)
        if not os.path.exists(ruta_completa):
            print(f"Icono no encontrado: {ruta_completa}")
            return None
        return ruta_completa
            
    def minimizar_aplicacion(self, nombre_app):
        self.logger.info(f"Minimizando aplicación: {nombre_app}")
        if self.usuario_actual:
            app_info = self.instancias_por_usuario[self.usuario_actual.tipo][nombre_app]
            if app_info["instancia"]:
                app_info["minimizada"] = True
                self.logger.info(f"{nombre_app} minimizada correctamente")
        else:
            self.logger.warning(f"Intento de minimizar {nombre_app} sin usuario actual")

    def toggle_aplicacion(self, nombre_app):#Generico
        self.logger.info(f"Alternando visibilidad de la aplicación: {nombre_app}")
        if self.usuario_actual:
            app_info = self.instancias_por_usuario[self.usuario_actual.tipo][nombre_app]
            if app_info["instancia"]:
                if app_info["minimizada"]:
                    app_info["instancia"].mostrar()
                    app_info["minimizada"] = False
                else:
                    app_info["instancia"].minimizar()
                    app_info["minimizada"] = True
                self.logger.info(f"Visibilidad de {nombre_app} alternada correctamente")
            else:
                self.logger.warning(f"Intento de alternar visibilidad de {nombre_app} sin instancia")
        else:
            self.logger.warning(f"Intento de alternar visibilidad de {nombre_app} sin usuario actual")

    """
    Al cerrar sesión, todas las aplicaciones del usuario actual se cierran correctamente.
    """
    
    def cerrar_todas_aplicaciones(self):
        self.logger.info("Cerrando todas las aplicaciones")
        if self.usuario_actual:
            # Cerrar aplicaciones regulares
            for app in self.instancias_por_usuario[self.usuario_actual.tipo].values():
                if app["instancia"]:
                    app["instancia"].cerrar()
            
            # Cerrar todas las instancias del editor
            editor_ids = list(self.editores_texto[self.usuario_actual.tipo].keys())
            for editor_id in editor_ids:
                self.cerrar_editor_texto(editor_id)
            
            # Reiniciar las estructuras de datos
            self.instancias_por_usuario[self.usuario_actual.tipo] = {
                nombre: {"instancia": None, "abierta": False, "minimizada": False}
                for nombre in self.aplicaciones if nombre != "Editor de Texto"
            }
            self.editores_texto[self.usuario_actual.tipo] = {}
            self.logger.info("Todas las aplicaciones cerradas correctamente")
    
    """
    Con estos nuevos cambios (metodos generales para las apps) tambien debemos editar la forma en que se abre cada aplicación
    Llamando nuestra funcion genérica abrir_aplicación
    """
    # Los métodos específicos de cada aplicación ahora utilizan el método genérico abrir_aplicacion donde solo pasamos el nombre
        
    # PARA LA CALCULADORA
    def abrir_calculadora(self):
        self.abrir_aplicacion("Calculadora")
    
    def cerrar_calculadora(self):
        self.cerrar_aplicacion("Calculadora")
    
    
    
    # PARA EL EDITOR DE TEXTO
    def abrir_editor_texto(self, nombre_archivo=None):
        """
        Abre una nueva instancia del editor de texto para un archivo específico.
        """
        self.logger.info(f"Intentando abrir editor de texto con archivo: {nombre_archivo}")
        
        if self.file_system is None:
            self.logger.error("Sistema de archivos no inicializado")
            return

        if self.usuario_actual:
            # Generamos un ID único para esta instancia del editor
            editor_id = f"Editor_{nombre_archivo}_{len(self.editores_texto[self.usuario_actual.tipo])}"
            
            # Creamos la nueva instancia
            instancia = AplicacionTexto(
                self.maestro,
                self,
                lambda id=editor_id: self.cerrar_editor_texto(id),
                lambda id=editor_id: self.minimizar_editor_texto(id),
                nombre_archivo
            )
            
            # Almacenamos la información de la instancia
            self.editores_texto[self.usuario_actual.tipo][editor_id] = {
                "instancia": instancia,
                "nombre_archivo": nombre_archivo,
                "minimizada": False
            }
            
            # Agregamos a la barra de tareas con un nombre único
            nombre_mostrado = f"Editor - {nombre_archivo}" if nombre_archivo else f"Editor sin título {len(self.editores_texto[self.usuario_actual.tipo])}"
            ruta_icono = self.obtener_ruta_icono("Editor de Texto")
            self.ventana_escritorio.agregar_a_barra_tareas(
                editor_id,
                lambda id=editor_id: self.toggle_editor_texto(id),
                ruta_icono,
                nombre_mostrado
            )
            
            self.agregar_proceso(nombre_mostrado, "En ejecución", "Aplicación")
            self.logger.info(f"Nueva instancia del editor creada: {editor_id}")

    def guardar_archivo(self, nombre_archivo, contenido):
        if self.file_system is None:
            self.logger.error("Sistema de archivos no inicializado")
            return False
            
        try:
            resultado = self.file_system.save_text_document(nombre_archivo, contenido)
            return resultado
        except Exception as e:
            self.logger.error(f"Error al guardar el archivo: {e}")
            return False

    def cargar_archivos(self):
        """
        Carga la lista de archivos para la aplicación que lo solicite.
        Este método debe ser llamado desde una instancia de aplicación que tenga un TreeView.
        """
        if self.file_system is None:
            self.logger.error("Sistema de archivos no inicializado")
            return []
            
        try:
            documentos = self.file_system.list_documents()
            return documentos
        except Exception as e:
            self.logger.error(f"Error al cargar archivos: {e}")
            return {}
        
    def cerrar_editor_texto(self, editor_id):
        """
        Cierra una instancia específica del editor de texto.
        """
        if self.usuario_actual and editor_id in self.editores_texto[self.usuario_actual.tipo]:
            editor_info = self.editores_texto[self.usuario_actual.tipo][editor_id]
            if editor_info["instancia"]:
                editor_info["instancia"].destroy()
                self.ventana_escritorio.quitar_de_barra_tareas(editor_id)
                nombre_mostrado = f"Editor - {editor_info['nombre_archivo']}" if editor_info['nombre_archivo'] else "Editor sin título"
                self.actualizar_estado_proceso(nombre_mostrado, "Terminado")
                del self.editores_texto[self.usuario_actual.tipo][editor_id]
                self.logger.info(f"Editor cerrado: {editor_id}")

    def minimizar_editor_texto(self, editor_id):
        """
        Minimiza una instancia específica del editor de texto.
        """
        if self.usuario_actual and editor_id in self.editores_texto[self.usuario_actual.tipo]:
            editor_info = self.editores_texto[self.usuario_actual.tipo][editor_id]
            editor_info["minimizada"] = True
            editor_info["instancia"].minimizar()
            self.logger.info(f"Editor minimizado: {editor_id}")

    def toggle_editor_texto(self, editor_id):
        """
        Alterna la visibilidad de una instancia específica del editor de texto.
        """
        if self.usuario_actual and editor_id in self.editores_texto[self.usuario_actual.tipo]:
            editor_info = self.editores_texto[self.usuario_actual.tipo][editor_id]
            if editor_info["minimizada"]:
                editor_info["instancia"].mostrar()
                editor_info["minimizada"] = False
            else:
                editor_info["instancia"].minimizar()
                editor_info["minimizada"] = True
            self.logger.info(f"Visibilidad alternada para editor: {editor_id}")
        
    
    
    # PARA EL VISOR DE ARCHIVOS    
    def abrir_documentos(self):
        """
        Abre la ventana de documentos y carga los archivos iniciales.
        """
        self.abrir_aplicacion("Documentos")
        # La carga de archivos ahora se maneja dentro de la instancia de VisorDocumentos

    def enviar_a_papelera(self, nombre_archivo):
        if self.file_system is None:
            self.logger.error("Sistema de archivos no inicializado")
            return False
            
        try:
            resultado = self.file_system.move_to_trash(nombre_archivo)
            if resultado:
                self.cargar_archivos()
            return resultado
        except Exception as e:
            self.logger.error(f"Error al enviar a papelera: {e}")
            return False
    
    def cerrar_documentos(self):
        self.cerrar_aplicacion("Documentos")
      
      
            
    # PARA LA PAPELERA
    def abrir_papelera(self):
        """Abre la ventana de la papelera y la inicializa"""
        if self.file_system is None:
            self.logger.error("Sistema de archivos no inicializado")
            return
            
        # Abre la ventana de la papelera
        self.abrir_aplicacion("Papelera")
        
        # Si la instancia existe, actualiza sus archivos
        if self.instancias_por_usuario[self.usuario_actual.tipo]["Papelera"]["instancia"]:
            self.instancias_por_usuario[self.usuario_actual.tipo]["Papelera"]["instancia"].cargar_archivos()

    def get_archivos_papelera(self):
        """Obtiene la lista de archivos en la papelera"""
        if self.file_system is None:
            self.logger.error("Sistema de archivos no inicializado")
            return []
            
        try:
            return self.file_system.list_trash()
        except Exception as e:
            self.logger.error(f"Error al listar archivos de la papelera: {e}")
            return []

    def restablecer_archivo(self, nombre_archivo):
        """Restablece un archivo desde la papelera"""
        if self.file_system is None:
            self.logger.error("Sistema de archivos no inicializado")
            return False
            
        try:
            resultado = self.file_system.restore_from_trash(nombre_archivo)
            
            # Actualizar las ventanas relevantes si están abiertas
            if self.instancias_por_usuario[self.usuario_actual.tipo]["Papelera"]["instancia"]:
                self.instancias_por_usuario[self.usuario_actual.tipo]["Papelera"]["instancia"].cargar_archivos()
            if self.instancias_por_usuario[self.usuario_actual.tipo]["Documentos"]["instancia"]:
                self.instancias_por_usuario[self.usuario_actual.tipo]["Documentos"]["instancia"].cargar_archivos()
                
            return resultado
        except Exception as e:
            self.logger.error(f"Error al restablecer archivo: {e}")
            return False

    def eliminar_archivo_permanentemente(self, nombre_archivo):
        """Elimina un archivo permanentemente de la papelera"""
        if self.file_system is None:
            self.logger.error("Sistema de archivos no inicializado")
            return False
            
        try:
            resultado = self.file_system.delete_permanently(nombre_archivo)
            
            # Actualizar la ventana de la papelera si está abierta
            if self.instancias_por_usuario[self.usuario_actual.tipo]["Papelera"]["instancia"]:
                self.instancias_por_usuario[self.usuario_actual.tipo]["Papelera"]["instancia"].cargar_archivos()
                
            return resultado
        except Exception as e:
            self.logger.error(f"Error al eliminar permanentemente: {e}")
            return False
        
    def cerrar_papelera(self):
        self.cerrar_aplicacion("Papelera")
        
    
    # PARA LAS VENTANAS EMERGENTES (para que se pedan ver encima de las apps)
    def mostrar_mensaje_emergente(self, titulo, mensaje, tipo="info"):
        self.maestro.attributes('-topmost', True)
        self.maestro.update()
        
        if tipo == "info":
            result = messagebox.showinfo(titulo, mensaje, parent=self.maestro)
        elif tipo == "error":
            result = messagebox.showerror(titulo, mensaje, parent=self.maestro)
        elif tipo == "warning":
            result = messagebox.showwarning(titulo, mensaje, parent=self.maestro)
        elif tipo == "yesno":
            result = messagebox.askyesno(titulo, mensaje, parent=self.maestro)
        
        self.maestro.attributes('-topmost', False)
        return result

    # Para los simpledialog.askstring
    def mostrar_dialogo_entrada(self, titulo, mensaje, valor_inicial=""):
        self.maestro.attributes('-topmost', True)
        self.maestro.update()
        
        result = simpledialog.askstring(titulo, mensaje, parent=self.maestro, initialvalue=valor_inicial)
        
        self.maestro.attributes('-topmost', False)
        return result
                
                
    # PARA EL S.O

    #Modificamos la ventana emergente
    def confirmar_apagado(self):# Esta función pide confirmación antes de apagar el sistema
        self.logger.info("Solicitando confirmación de apagado")
        if self.mostrar_mensaje_emergente("Confirmar apagado", "¿Está seguro que desea apagar el sistema?", tipo="yesno"):
            self.logger.info("Apagado confirmado por el usuario")
            self.iniciar_apagado()
        else:
            self.logger.info("Apagado cancelado por el usuario")
    
    def iniciar_apagado(self):# Esta función inicia el proceso de apagado
        self.logger.info("Iniciando proceso de apagado")
        # Quitamos todos los elementos de la ventana principal
        for widget in self.maestro.winfo_children():
            widget.destroy()
        # Mostramos la pantalla de apagado
        self.ventana_apagar.mostrar()
        self.logger.info("Proceso de apagado completado")
    
    def cerrar_sistema_operativo(self):# Esta función cierra completamente la aplicación (Sistema Operativo), se llama desde venatana_apagar
        self.logger.info("Cerrando la aplicación S.O completamente")
        self.maestro.quit()
        self.logger.info("Aplicación S.O cerrada correctamente")