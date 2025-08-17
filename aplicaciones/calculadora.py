from .aplicacion import Aplicacion
import tkinter as tk
from tkinter import ttk

class Calculadora(Aplicacion):
    def __init__(self, master, controlador, cerrar_callback, minimizar_callback):
        super().__init__(master, controlador, cerrar_callback, minimizar_callback, "Calculadora")
        self.geometry("240x320")
        self.resizable(False, False)
        self.configure(bg='#F0F0F0')
        self.crear_widgets()
        
    def crear_widgets(self):
        self.frame_principal.configure(bg='#F0F0F0')
        for i in range(4):
            self.frame_principal.columnconfigure(i, weight=1)
        for i in range(6):
            self.frame_principal.rowconfigure(i, weight=1)

        # Display
        self.display = ttk.Entry(self.frame_principal, justify='right', font=('Arial', 20))
        self.display.grid(row=0, column=0, columnspan=4, sticky='nsew', padx=5, pady=15)

        # Botones
        botones = [
            ('C', '#FFB3BA'), ('⌫', '#FFB3BA'), ('%', '#BAFFC9'), ('/', '#BAFFC9'),
            ('7', '#F0F0F0'), ('8', '#F0F0F0'), ('9', '#F0F0F0'), ('*', '#BAFFC9'),
            ('4', '#F0F0F0'), ('5', '#F0F0F0'), ('6', '#F0F0F0'), ('-', '#BAFFC9'),
            ('1', '#F0F0F0'), ('2', '#F0F0F0'), ('3', '#F0F0F0'), ('+', '#BAFFC9'),
            ('0', '#F0F0F0'), ('.', '#F0F0F0'), ('=', '#BAE1FF')
        ]

        row, col = 1, 0
        for boton, color in botones:
            cmd = lambda x=boton: self.click(x)
            btn = tk.Button(self.frame_principal, text=boton, command=cmd,
                            font=('Arial', 14), bg=color, fg='#333333',
                            relief='raised', bd=3)
            btn.grid(row=row, column=col, sticky='nsew', padx=2, pady=2)
            col += 1
            if col > 3:
                col = 0
                row += 1

        # Botón '=' ocupa dos columnas
        self.frame_principal.grid_columnconfigure(3, weight=2)
        btn.grid(columnspan=2, sticky='nsew')

    def click(self, key):
        if key == '=':
            try:
                result = eval(self.display.get())
                self.display.delete(0, tk.END)
                self.display.insert(tk.END, str(result))
            except:
                self.display.delete(0, tk.END)
                self.display.insert(tk.END, "Error")
        elif key == 'C':
            self.display.delete(0, tk.END)
        elif key == '⌫':
            texto = self.display.get()[:-1]
            self.display.delete(0, tk.END)
            self.display.insert(0, texto)
        else:
            self.display.insert(tk.END, key)
            
            
"""
Notas sobre la ventana de la calculadora:

1. Establecimos un tamaño fijo de 300x400 píxeles para la ventana de la calculadora.
2. Hicimos que la ventana no sea redimensionable para mantener la coherencia del diseño.
3. Aumentamos el tamaño de la fuente en el display y los botones para mejorar la legibilidad.
4. Usamos `tk.Button` en lugar de `ttk.Button` para tener mayor control sobre el estilo.
5. Configuramos las filas y columnas del frame principal para que se expandan de manera uniforme.
6. Ajustamos el padding y los bordes para optimizar la apariencia visual.
"""