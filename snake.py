"""
Juego de la serpiente (Snake) con pantalla de inicio, niveles y obstáculos
Asignatura: Lógica de programación - UIDE
Estudiante: David Francisco Revelo López

Solo usa módulos que vienen con Python (tkinter, random y os): no hay que instalar nada.

El código sigue el diseño de los diagramas:
  - Clase Juego ........ motor del juego: reglas, movimiento, choques, puntaje y niveles
                         (guarda también los datos de Serpiente, Comida y Puntaje).
  - Clase Aplicacion ... pantallas (menú, instrucciones, juego, fin), teclado y mouse
                         (controlador de entrada) y temporizador (marca cada turno).
"""
import os
import random
import tkinter as tk

# ---------------------------------------------------------------
# 1. CONFIGURACIÓN (se puede cambiar sin tocar el resto del código)
# ---------------------------------------------------------------
COLUMNAS = 20            # ancho del tablero, en casillas
FILAS = 20               # alto del tablero, en casillas
TAMANO = 25              # tamaño de cada casilla, en píxeles
ALTO_BARRA = 40          # altura de la barra superior (puntaje, nivel y récord)
ANCHO = COLUMNAS * TAMANO
ALTO = ALTO_BARRA + FILAS * TAMANO

PUNTOS_POR_COMIDA = 10
PUNTOS_POR_NIVEL = 50    # cada 50 puntos se sube de nivel y cambia el mapa

# Dificultades: (nombre, milisegundos entre turnos). Menos milisegundos = más rápido.
DIFICULTADES = [("Fácil", 200), ("Normal", 130), ("Difícil", 80)]
REDUCCION_POR_NIVEL = 8  # cada nivel el juego se acelera un poco
MS_MINIMO = 50           # velocidad máxima permitida

# Archivo donde se guarda el mejor puntaje (queda junto a este programa)
ARCHIVO_RECORD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "record.txt")

# Colores de la UIDE (guinda y dorado) y apoyo
GUINDA = "#920047"
DORADO = "#E8A900"
DORADO_CLARO = "#FFD966"
FONDO = "#1B000E"
TABLERO = "#2D0017"
CREMA = "#FFF3E0"
OBSTACULO = "#B3005A"

# Cada dirección es el cambio (x, y) que produce en la cabeza de la serpiente.
MOVIMIENTOS = {"Up": (0, -1), "Down": (0, 1), "Left": (-1, 0), "Right": (1, 0)}

# La serpiente no puede girar en sentido contrario al actual.
OPUESTAS = {"Up": "Down", "Down": "Up", "Left": "Right", "Right": "Left"}

# Teclas que entiende el juego (flechas y WASD).
TECLAS = {
    "Up": "Up", "w": "Up", "W": "Up",
    "Down": "Down", "s": "Down", "S": "Down",
    "Left": "Left", "a": "Left", "A": "Left",
    "Right": "Right", "d": "Right", "D": "Right",
}


# ---------------------------------------------------------------
# 2. FUNCIONES AUXILIARES: mapas y récord
# ---------------------------------------------------------------
def crear_mapa(nivel):
    """Devuelve el conjunto de casillas (x, y) con obstáculos para el nivel dado.
    Los obstáculos quedan lejos de la zona de salida de la serpiente (filas de abajo)."""
    obstaculos = set()
    if nivel == 2:
        # Una barra horizontal en el centro
        for x in range(5, 15):
            obstaculos.add((x, 8))
    elif nivel == 3:
        # Cuatro bloques de 2x2, uno en cada esquina
        for esquina_x, esquina_y in [(4, 4), (14, 4), (4, 13), (14, 13)]:
            for dx in range(2):
                for dy in range(2):
                    obstaculos.add((esquina_x + dx, esquina_y + dy))
    elif nivel == 4:
        # Dos paredes verticales, una abierta arriba y otra abajo
        for y in range(3, 12):
            obstaculos.add((6, y))
        for y in range(6, 15):
            obstaculos.add((13, y))
    elif nivel >= 5:
        # Laberinto con tres barras horizontales (del nivel 5 en adelante)
        for x in range(2, 13):
            obstaculos.add((x, 5))
            obstaculos.add((x, 13))
        for x in range(7, 18):
            obstaculos.add((x, 9))
    return obstaculos  # el nivel 1 no tiene obstáculos


def cargar_record():
    """Lee el mejor puntaje guardado; si no hay archivo, devuelve 0."""
    try:
        with open(ARCHIVO_RECORD, "r") as archivo:
            return int(archivo.read().strip())
    except (OSError, ValueError):
        return 0


def guardar_record(valor):
    """Guarda el mejor puntaje en el archivo."""
    try:
        with open(ARCHIVO_RECORD, "w") as archivo:
            archivo.write(str(valor))
    except OSError:
        pass  # si no se puede escribir, el juego sigue funcionando igual


# ---------------------------------------------------------------
# 3. MOTOR DEL JUEGO (no dibuja nada: solo aplica las reglas)
# ---------------------------------------------------------------
class Juego:
    def __init__(self):
        self.reiniciar()

    def reiniciar(self):
        """Estado inicial (casos de uso: Iniciar juego y Reiniciar partida)."""
        self.nivel = 1
        self.obstaculos = crear_mapa(1)
        self.puntaje = 0
        self.terminado = False
        self.ganado = False
        self.pausado = False
        self.nivel_nuevo = False       # se activa cuando se sube de nivel
        self.colocar_serpiente()
        self.comida = None
        self.nueva_comida()

    def colocar_serpiente(self):
        """Pone la serpiente (3 casillas) en la zona de salida, mirando a la derecha."""
        y = FILAS - 3
        # El cuerpo es una lista de casillas (x, y). La posición 0 es la cabeza.
        self.cuerpo = [(5, y), (4, y), (3, y)]
        self.direccion = "Right"         # dirección con la que se movió en el último turno
        self.direccion_pedida = "Right"  # dirección que el jugador pidió para el próximo turno

    def cambiar_direccion(self, nueva):
        """Caso de uso: Cambiar dirección. Ignora el giro de 180 grados."""
        if nueva != OPUESTAS[self.direccion]:
            self.direccion_pedida = nueva

    def alternar_pausa(self):
        """Caso de uso: Pausar o reanudar."""
        if not self.terminado:
            self.pausado = not self.pausado

    def nueva_comida(self):
        """Pone la comida en una casilla libre (sin serpiente ni obstáculos)."""
        if len(self.cuerpo) + len(self.obstaculos) >= COLUMNAS * FILAS:
            # No queda dónde poner comida: el jugador llenó el tablero
            self.comida = None
            self.terminado = True
            self.ganado = True
            return
        while True:  # se repite hasta encontrar una casilla libre
            casilla = (random.randrange(COLUMNAS), random.randrange(FILAS))
            if casilla not in self.cuerpo and casilla not in self.obstaculos:
                self.comida = casilla
                return

    def pasar_nivel(self):
        """Sube de nivel: carga un mapa nuevo y devuelve la serpiente a la salida."""
        self.nivel += 1
        self.obstaculos = crear_mapa(self.nivel)
        self.colocar_serpiente()
        self.nueva_comida()
        self.nivel_nuevo = True

    def hay_colision(self, cabeza):
        """Caso de uso: Verificar colisión. Devuelve True si la cabeza choca."""
        x, y = cabeza
        # Choque con una pared (se sale del tablero)
        if x < 0 or x >= COLUMNAS or y < 0 or y >= FILAS:
            return True
        # Choque con un obstáculo del mapa
        if cabeza in self.obstaculos:
            return True
        # Choque con el propio cuerpo (la cola no cuenta: se mueve en este turno)
        if cabeza in self.cuerpo[:-1]:
            return True
        return False

    def turno(self):
        """Un turno del juego (caso de uso: Mover serpiente)."""
        if self.pausado or self.terminado:
            return

        self.direccion = self.direccion_pedida
        dx, dy = MOVIMIENTOS[self.direccion]
        x, y = self.cuerpo[0]
        nueva_cabeza = (x + dx, y + dy)

        if self.hay_colision(nueva_cabeza):          # Terminar juego
            self.terminado = True
            return

        self.cuerpo.insert(0, nueva_cabeza)          # la cabeza avanza una casilla

        if nueva_cabeza == self.comida:              # Comer comida
            self.puntaje += PUNTOS_POR_COMIDA        # Aumentar puntaje
            if self.puntaje // PUNTOS_POR_NIVEL + 1 > self.nivel:
                self.pasar_nivel()                   # llegó a los puntos del siguiente nivel
            else:
                self.nueva_comida()                  # la cola no se quita: Hacer crecer la serpiente
        else:
            self.cuerpo.pop()                        # sin comida, la cola avanza y no crece


# ---------------------------------------------------------------
# 4. INTERFAZ: pantallas, teclado, mouse y temporizador
# ---------------------------------------------------------------
class Aplicacion:
    def __init__(self):
        self.juego = Juego()
        self.record = cargar_record()
        self.nuevo_record = False
        self.dificultad = 1              # posición en DIFICULTADES (1 = Normal)
        self.estado = "menu"             # menu, instrucciones, jugando, transicion o fin
        self.botones = []                # botones de la pantalla actual
        self.seleccion = 0               # botón resaltado (teclado o mouse)

        self.ventana = tk.Tk()
        self.ventana.title("Snake - Lógica de programación")
        self.ventana.resizable(False, False)
        self.lienzo = tk.Canvas(self.ventana, width=ANCHO, height=ALTO, bg=FONDO,
                                highlightthickness=0)
        self.lienzo.pack()

        # Controlador de entrada: teclado y mouse
        self.ventana.bind("<Key>", self.al_presionar_tecla)
        self.lienzo.bind("<Button-1>", self.al_hacer_clic)
        self.lienzo.bind("<Motion>", self.al_mover_mouse)

        self.ir_a("menu")
        self.bucle()                     # arranca el temporizador
        self.ventana.mainloop()

    # ----- cambio de pantalla y botones -----
    def ir_a(self, estado):
        self.estado = estado
        self.seleccion = 0
        self.armar_botones()
        self.dibujar()

    def armar_botones(self):
        """Crea la lista de botones de la pantalla actual: (texto, acción, y inicial)."""
        if self.estado == "menu":
            nombre = DIFICULTADES[self.dificultad][0]
            definicion = [("Jugar", "jugar"), (f"Dificultad:  < {nombre} >", "dificultad"),
                          ("Instrucciones", "instrucciones"), ("Salir", "salir")]
            y_inicial, alto, ancho = 235, 48, 260
        elif self.estado == "instrucciones":
            definicion = [("Volver", "menu")]
            y_inicial, alto, ancho = ALTO - 100, 48, 220
        elif self.estado == "fin":
            definicion = [("Jugar de nuevo", "jugar"), ("Menú principal", "menu")]
            y_inicial, alto, ancho = 345, 44, 240
        else:
            definicion = []
            y_inicial, alto, ancho = 0, 0, 0

        self.botones = []
        for posicion, (texto, accion) in enumerate(definicion):
            x1 = (ANCHO - ancho) // 2
            y1 = y_inicial + posicion * (alto + 14)
            self.botones.append({"texto": texto, "accion": accion,
                                 "rect": (x1, y1, x1 + ancho, y1 + alto)})

    def ejecutar(self, accion):
        """Hace lo que indica el botón elegido (con mouse o con teclado)."""
        if accion == "jugar":
            self.iniciar_partida()
        elif accion == "dificultad":
            self.cambiar_dificultad(1)
        elif accion == "instrucciones":
            self.ir_a("instrucciones")
        elif accion == "menu":
            self.ir_a("menu")
        elif accion == "salir":
            self.ventana.destroy()

    def cambiar_dificultad(self, paso):
        self.dificultad = (self.dificultad + paso) % len(DIFICULTADES)
        self.armar_botones()
        self.dibujar()

    def iniciar_partida(self):
        self.juego.reiniciar()
        self.nuevo_record = False
        self.ir_a("jugando")

    # ----- entrada: teclado y mouse -----
    def al_presionar_tecla(self, evento):
        tecla = evento.keysym
        if self.estado == "jugando":
            if tecla in TECLAS:
                self.juego.cambiar_direccion(TECLAS[tecla])
            elif tecla in ("space", "p", "P"):
                self.juego.alternar_pausa()
            elif tecla in ("r", "R"):
                self.iniciar_partida()
            elif tecla == "Escape":
                self.ir_a("menu")
        elif self.estado in ("menu", "instrucciones", "fin"):
            self.manejar_teclado_menu(tecla)

    def manejar_teclado_menu(self, tecla):
        """Menús con el teclado: arriba/abajo eligen, Enter acepta, izquierda/derecha cambian la dificultad."""
        cantidad = len(self.botones)
        accion = self.botones[self.seleccion]["accion"]
        if tecla in ("Up", "w", "W"):
            self.seleccion = (self.seleccion - 1) % cantidad
        elif tecla in ("Down", "s", "S"):
            self.seleccion = (self.seleccion + 1) % cantidad
        elif tecla in ("Return", "KP_Enter", "space"):
            self.ejecutar(accion)
            return
        elif tecla in ("Left", "a", "A") and accion == "dificultad":
            self.cambiar_dificultad(-1)
            return
        elif tecla in ("Right", "d", "D") and accion == "dificultad":
            self.cambiar_dificultad(1)
            return
        elif tecla in ("r", "R") and self.estado == "fin":
            self.iniciar_partida()
            return
        elif tecla == "Escape" and self.estado != "menu":
            self.ir_a("menu")
            return
        self.dibujar()

    def boton_en(self, x, y):
        """Devuelve el número del botón que está bajo el mouse, o None."""
        for posicion, boton in enumerate(self.botones):
            x1, y1, x2, y2 = boton["rect"]
            if x1 <= x <= x2 and y1 <= y <= y2:
                return posicion
        return None

    def al_mover_mouse(self, evento):
        posicion = self.boton_en(evento.x, evento.y)
        if posicion is not None and posicion != self.seleccion:
            self.seleccion = posicion
            self.dibujar()

    def al_hacer_clic(self, evento):
        posicion = self.boton_en(evento.x, evento.y)
        if posicion is not None:
            self.seleccion = posicion
            self.ejecutar(self.botones[posicion]["accion"])

    # ----- temporizador y estados de la partida -----
    def ms_turno(self):
        """Milisegundos entre turnos: depende de la dificultad y del nivel."""
        base = DIFICULTADES[self.dificultad][1]
        return max(MS_MINIMO, base - (self.juego.nivel - 1) * REDUCCION_POR_NIVEL)

    def bucle(self):
        """En cada turno mueve el juego, revisa si hay cambio de nivel o fin, y se vuelve a programar."""
        if self.estado == "jugando":
            self.juego.turno()
            if self.juego.terminado:
                self.terminar_partida()
            elif self.juego.nivel_nuevo:
                self.juego.nivel_nuevo = False
                self.estado = "transicion"
                self.dibujar()
                self.ventana.after(1300, self.terminar_transicion)
            else:
                self.dibujar()
        self.ventana.after(self.ms_turno(), self.bucle)

    def terminar_transicion(self):
        if self.estado == "transicion":
            self.estado = "jugando"
            self.dibujar()

    def terminar_partida(self):
        """Guarda el récord si corresponde y muestra la pantalla de fin."""
        if self.juego.puntaje > self.record:
            self.record = self.juego.puntaje
            self.nuevo_record = True
            guardar_record(self.record)
        self.ir_a("fin")

    # ----- dibujo -----
    def dibujar(self):
        self.lienzo.delete("all")
        if self.estado == "menu":
            self.dibujar_menu()
        elif self.estado == "instrucciones":
            self.dibujar_instrucciones()
        else:
            self.dibujar_juego()
            if self.estado == "transicion":
                self.cartel(f"Nivel {self.juego.nivel}", "¡Nuevo mapa!")
            elif self.estado == "fin":
                self.dibujar_fin()
            elif self.juego.pausado:
                self.cartel("Pausa", "Espacio para seguir")

    def dibujar_botones(self):
        for posicion, boton in enumerate(self.botones):
            x1, y1, x2, y2 = boton["rect"]
            elegido = posicion == self.seleccion
            self.lienzo.create_rectangle(x1, y1, x2, y2, fill=DORADO if elegido else GUINDA,
                                         outline=DORADO, width=2)
            self.lienzo.create_text((x1 + x2) // 2, (y1 + y2) // 2, text=boton["texto"],
                                    fill=FONDO if elegido else CREMA, font=("Arial", 15, "bold"))

    def dibujar_menu(self):
        self.lienzo.create_text(ANCHO // 2, 95, text="SNAKE", fill=DORADO,
                                font=("Arial", 48, "bold"))
        self.lienzo.create_text(ANCHO // 2, 145, text="Lógica de programación · UIDE",
                                fill=CREMA, font=("Arial", 12))
        self.lienzo.create_text(ANCHO // 2, 180, text=f"Mejor puntaje: {self.record}",
                                fill=DORADO_CLARO, font=("Arial", 14, "bold"))
        # Serpiente decorativa bajo el título
        for i in range(8):
            x = ANCHO // 2 - 64 + i * 16
            self.lienzo.create_rectangle(x, 200, x + 13, 213, outline="",
                                         fill=DORADO_CLARO if i == 7 else DORADO)
        self.dibujar_botones()
        self.lienzo.create_text(ANCHO // 2, ALTO - 30, fill=CREMA, font=("Arial", 10),
                                text="Usa el mouse, o las flechas y Enter")

    def dibujar_instrucciones(self):
        self.lienzo.create_text(ANCHO // 2, 60, text="Instrucciones", fill=DORADO,
                                font=("Arial", 28, "bold"))
        lineas = [
            "CONTROLES",
            "Flechas o W A S D: mover la serpiente",
            "Espacio o P: pausar / reanudar",
            "R: reiniciar la partida",
            "Esc: volver al menú",
            "",
            "REGLAS",
            "• Come la comida blanca: crece y suma 10 puntos.",
            "• Cada 50 puntos subes de nivel y cambia el mapa.",
            "• Chocar con una pared, un obstáculo o tu",
            "   cuerpo termina la partida.",
            "• Cada nivel es un poco más rápido.",
        ]
        self.lienzo.create_text(40, 110, text="\n".join(lineas), anchor="nw", fill=CREMA,
                                font=("Arial", 12), justify="left")
        self.dibujar_botones()

    def casilla_a_rect(self, casilla, margen):
        x, y = casilla
        return (x * TAMANO + margen, ALTO_BARRA + y * TAMANO + margen,
                (x + 1) * TAMANO - margen, ALTO_BARRA + (y + 1) * TAMANO - margen)

    def dibujar_juego(self):
        # Barra superior
        self.lienzo.create_text(10, ALTO_BARRA // 2, anchor="w", fill=CREMA, font=("Arial", 13, "bold"),
                                text=f"Puntaje: {self.juego.puntaje}")
        self.lienzo.create_text(ANCHO // 2, ALTO_BARRA // 2, fill=DORADO, font=("Arial", 13, "bold"),
                                text=f"Nivel {self.juego.nivel}")
        self.lienzo.create_text(ANCHO - 10, ALTO_BARRA // 2, anchor="e", fill=CREMA,
                                font=("Arial", 13, "bold"), text=f"Récord: {self.record}")
        # Tablero
        self.lienzo.create_rectangle(0, ALTO_BARRA, ANCHO, ALTO, fill=TABLERO, outline="")
        for casilla in self.juego.obstaculos:
            self.lienzo.create_rectangle(*self.casilla_a_rect(casilla, 0), fill=OBSTACULO,
                                         outline=GUINDA)
        if self.juego.comida is not None:
            self.lienzo.create_oval(*self.casilla_a_rect(self.juego.comida, 3), fill="white",
                                    outline="")
        for posicion, parte in enumerate(self.juego.cuerpo):
            color = DORADO_CLARO if posicion == 0 else DORADO   # la cabeza es más clara
            self.lienzo.create_rectangle(*self.casilla_a_rect(parte, 1), fill=color, outline="")

    def cartel(self, titulo, subtitulo):
        centro_y = ALTO_BARRA + FILAS * TAMANO // 2
        self.lienzo.create_rectangle(70, centro_y - 55, ANCHO - 70, centro_y + 55, fill=FONDO,
                                     outline=DORADO, width=2)
        self.lienzo.create_text(ANCHO // 2, centro_y - 15, text=titulo, fill=DORADO,
                                font=("Arial", 26, "bold"))
        self.lienzo.create_text(ANCHO // 2, centro_y + 25, text=subtitulo, fill=CREMA,
                                font=("Arial", 13))

    def dibujar_fin(self):
        titulo = "¡Ganaste!" if self.juego.ganado else "Fin del juego"
        self.lienzo.create_rectangle(50, 175, ANCHO - 50, 475, fill=FONDO, outline=DORADO, width=2)
        self.lienzo.create_text(ANCHO // 2, 215, text=titulo, fill=DORADO, font=("Arial", 28, "bold"))
        self.lienzo.create_text(ANCHO // 2, 258, fill=CREMA, font=("Arial", 14),
                                text=f"Puntaje: {self.juego.puntaje}   ·   Nivel: {self.juego.nivel}")
        mensaje = "¡Nuevo récord!" if self.nuevo_record else f"Récord: {self.record}"
        self.lienzo.create_text(ANCHO // 2, 292, text=mensaje, fill=DORADO_CLARO,
                                font=("Arial", 14, "bold"))
        self.dibujar_botones()


if __name__ == "__main__":
    Aplicacion()
