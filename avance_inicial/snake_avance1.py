"""
Snake - AVANCE INICIAL (Paso 1)
Asignatura: Lógica de programación - UIDE
Estudiante: David Francisco Revelo López

Lo que ya funciona en este avance:
  - Tablero dibujado en una ventana (tkinter).
  - Serpiente que avanza sola en cada turno (temporizador).
  - Cambio de dirección con las flechas, sin poder girar 180 grados.
  - El juego termina si la serpiente choca con una pared.
Todavía falta: comida, crecimiento, puntaje, pausa y reinicio (se agregan en el Paso 2).
"""
import tkinter as tk

COLUMNAS = 20
FILAS = 20
TAMANO = 25
MS_POR_TURNO = 150

MOVIMIENTOS = {"Up": (0, -1), "Down": (0, 1), "Left": (-1, 0), "Right": (1, 0)}
OPUESTAS = {"Up": "Down", "Down": "Up", "Left": "Right", "Right": "Left"}

# La serpiente es una lista de casillas (x, y); la posición 0 es la cabeza.
cuerpo = [(10, 10), (9, 10), (8, 10)]
direccion = "Right"
direccion_pedida = "Right"
terminado = False

ventana = tk.Tk()
ventana.title("Snake - Avance inicial")
lienzo = tk.Canvas(ventana, width=COLUMNAS * TAMANO, height=FILAS * TAMANO, bg="#1e1e1e")
lienzo.pack()


def al_presionar_tecla(evento):
    """Guarda la dirección pedida si no es la contraria a la actual."""
    global direccion_pedida
    if evento.keysym in MOVIMIENTOS and evento.keysym != OPUESTAS[direccion]:
        direccion_pedida = evento.keysym


def turno():
    """Mueve la serpiente una casilla y revisa si chocó con una pared."""
    global direccion, terminado
    if terminado:
        return
    direccion = direccion_pedida
    dx, dy = MOVIMIENTOS[direccion]
    x, y = cuerpo[0]
    nueva_cabeza = (x + dx, y + dy)

    if nueva_cabeza[0] < 0 or nueva_cabeza[0] >= COLUMNAS or nueva_cabeza[1] < 0 or nueva_cabeza[1] >= FILAS:
        terminado = True          # chocó con una pared
        return

    cuerpo.insert(0, nueva_cabeza)   # avanza la cabeza
    cuerpo.pop()                     # avanza la cola (todavía no crece)


def dibujar():
    lienzo.delete("all")
    for x, y in cuerpo:
        lienzo.create_rectangle(x * TAMANO + 1, y * TAMANO + 1, (x + 1) * TAMANO - 1,
                                (y + 1) * TAMANO - 1, fill="#2e7d32", outline="")
    if terminado:
        lienzo.create_text(COLUMNAS * TAMANO // 2, FILAS * TAMANO // 2, text="Fin del juego",
                           fill="white", font=("Arial", 20, "bold"))


def bucle():
    turno()
    dibujar()
    ventana.after(MS_POR_TURNO, bucle)


ventana.bind("<Key>", al_presionar_tecla)
bucle()
ventana.mainloop()
