"""
Pruebas automáticas de la lógica del juego (no abren ninguna ventana).

Cómo ejecutarlas, desde la carpeta del proyecto:
    python -m unittest discover -s pruebas -p "pruebas*.py" -v
"""
import os
import random
import sys
import types
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
try:
    import tkinter  # noqa: F401  (las pruebas no lo usan, pero snake.py lo importa)
except ImportError:
    sys.modules["tkinter"] = types.ModuleType("tkinter")

import snake
from snake import Juego, crear_mapa, COLUMNAS, FILAS, PUNTOS_POR_NIVEL


class PruebasJuego(unittest.TestCase):
    def test_no_puede_girar_180_grados(self):
        juego = Juego()
        juego.cambiar_direccion("Left")          # va a la derecha: el giro contrario se ignora
        self.assertEqual(juego.direccion_pedida, "Right")

    def test_avanza_una_casilla_sin_crecer(self):
        juego = Juego()
        x, y = juego.cuerpo[0]
        juego.comida = (0, 0)
        juego.turno()
        self.assertEqual(juego.cuerpo[0], (x + 1, y))
        self.assertEqual(len(juego.cuerpo), 3)

    def test_comer_hace_crecer_y_suma_puntos(self):
        juego = Juego()
        x, y = juego.cuerpo[0]
        juego.comida = (x + 1, y)
        juego.turno()
        self.assertEqual(len(juego.cuerpo), 4)
        self.assertEqual(juego.puntaje, 10)
        self.assertNotIn(juego.comida, juego.cuerpo)

    def test_pausa_detiene_el_juego(self):
        juego = Juego()
        juego.alternar_pausa()
        antes = list(juego.cuerpo)
        juego.turno()
        self.assertEqual(juego.cuerpo, antes)

    def test_choque_con_pared(self):
        juego = Juego()
        juego.cuerpo = [(COLUMNAS - 1, 5), (COLUMNAS - 2, 5), (COLUMNAS - 3, 5)]
        juego.comida = (0, 0)
        juego.turno()
        self.assertTrue(juego.terminado)

    def test_choque_con_obstaculo(self):
        juego = Juego()
        juego.nivel = 2
        juego.obstaculos = crear_mapa(2)
        juego.cuerpo = [(5, 9), (4, 9), (3, 9)]
        juego.direccion = juego.direccion_pedida = "Up"
        juego.comida = (0, 0)
        juego.turno()                             # (5, 8) es parte de la barra del nivel 2
        self.assertTrue(juego.terminado)

    def test_choque_con_el_propio_cuerpo(self):
        juego = Juego()
        juego.cuerpo = [(5, 5), (5, 6), (6, 6), (6, 5), (6, 4), (5, 4)]
        juego.direccion = juego.direccion_pedida = "Left"
        juego.comida = (0, 0)
        juego.cambiar_direccion("Down")
        juego.turno()
        self.assertTrue(juego.terminado)

    def test_subir_de_nivel_cambia_el_mapa(self):
        juego = Juego()
        juego.puntaje = PUNTOS_POR_NIVEL - 10
        x, y = juego.cuerpo[0]
        juego.comida = (x + 1, y)
        juego.turno()
        self.assertEqual(juego.nivel, 2)
        self.assertEqual(juego.obstaculos, crear_mapa(2))
        self.assertEqual(juego.cuerpo, [(5, FILAS - 3), (4, FILAS - 3), (3, FILAS - 3)])

    def test_mapas_dejan_libre_la_salida_y_no_encierran_zonas(self):
        for nivel in range(1, 9):
            obstaculos = crear_mapa(nivel)
            for casilla in [(x, FILAS - 3) for x in range(3, COLUMNAS)]:
                self.assertNotIn(casilla, obstaculos)
            libres = {(x, y) for x in range(COLUMNAS) for y in range(FILAS)} - obstaculos
            visto, pila = {(5, FILAS - 3)}, [(5, FILAS - 3)]
            while pila:
                x, y = pila.pop()
                for vecino in [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]:
                    if vecino in libres and vecino not in visto:
                        visto.add(vecino)
                        pila.append(vecino)
            self.assertEqual(visto, libres, f"zona encerrada en el nivel {nivel}")

    def test_partidas_aleatorias_largas(self):
        for _ in range(20):
            juego = Juego()
            for _ in range(1500):
                juego.cambiar_direccion(random.choice(["Up", "Down", "Left", "Right"]))
                juego.turno()
                if juego.terminado:
                    juego.reiniciar()
                self.assertNotIn(juego.comida, juego.cuerpo)
                self.assertNotIn(juego.comida, juego.obstaculos)


if __name__ == "__main__":
    unittest.main()
