# Proyecto GatOS versión X2
Manuela Vallejo Toro - Grupo 3

## Concepto General

GatOS simula un Sistema Operativo (S.O), siguiendo la arquitectura de programación orientada a objetos MVC (Modelo-Vista-Controlador).

## Estructura del Proyecto

Proyecto SO X0/
│
├── aplicaciones/
│   ├── calculadora.py
│   └── editor_texto.py
│
├── controlador/
│   └── controlador.py
│
├── modelo/
│   └── usuario.py
│
├── recursos/
│   └── gato_logo.png
│
├── vista/
│   ├── ventana_apagar.py
│   ├── ventana_inicio.py
│   ├── ventana_usuarios.py
│   └── ventana_escritorio.py
│
├── main.py
└── README.md

## Descripción de Componentes

* **Proyecto SO X0/** - Es la carpeta principal que alberga todo el proyecto.

* **aplicaciones/** - Contiene todas las aplicaciones que se podrán abrir desde el escritorio, como calculadora, editor de texto, entre otras. En esta entrega, aún no hay ninguna funcional, solo se ven sus respectivos botones en el escritorio.

* **controlador/** - Contiene la clase del controlador donde están las funciones principales y se encarga de comunicar todas las clases siguiendo el patrón MVC.

* **modelo/** - Contiene nuestro modelo de usuario. En esta versión tenemos 3 tipos: administrador, usuario normal e invitado.

* **recursos/** - Almacena el contenido multimedia del S.O. Por el momento, solo contiene una imagen que se utiliza en la vista de usuarios.

* **vista/** - Contiene las diferentes interfaces de usuario del sistema:

  - **ventana_apagar.py**: Simula la pantalla de cierre del S.O.
  
  - **ventana_inicio.py**: Muestra un emoji simulando el icono inicial del S.O, el nombre del S.O, y una barra de progreso que simula la carga del sistema. Cuando la barra termina de cargar, se destruye y da paso a la siguiente vista (ventana_usuarios).
  
  - **ventana_usuarios.py**: Permite elegir entre los 3 tipos de usuarios disponibles. Solo el administrador requiere contraseña. En la parte inferior derecha hay una 'x' para apagar el sistema operativo.
  
  - **ventana_escritorio.py**: El escritorio cuenta con:
    * Una barra de tareas que contiene el icono del S.O.
    * Un botón de inicio donde se puede cerrar sesión para cambiar de perfil de usuario o apagar el S.O.
    * Opciones adicionales que dependen del tipo de usuario.
    * Un reloj que muestra la hora real al final de la barra de tareas.
    * Una etiqueta en la parte inferior derecha, fuera de la barra de tareas, que muestra el usuario actual.

* **main.py** - Es el punto de entrada principal del programa. Inicializa la aplicación y crea la ventana principal.

* **README.md** - Contiene la documentación principal del proyecto, incluyendo instrucciones de instalación y uso.

## Notas Adicionales

- El sistema utiliza la biblioteca tkinter para la interfaz gráfica.
- La contraseña para el usuario administrador es "admin123".
- Las aplicaciones como calculadora y editor de texto están previstas para futuras versiones, pero aún no son funcionales en esta entrega.

## Pasos para ejecutar el programa en otro pc
- Installar Visual Studio Code
- Instalar Python 
- Abrir el proyecto en visual, abrir la consola he instalar:
  python -m pip install pillow
- Ejecutar el programa: 
  python3 main.py
