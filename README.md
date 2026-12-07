# Snake (juego de la serpiente) en Python

Proyecto de **Lógica de programación** (UIDE).
Estudiante: David Francisco Revelo López · Docente: Estefania Vanessa Heredia Jimenez

El juego se programó a partir del diseño hecho antes: diagrama de casos de uso y diagrama de componentes.
Tiene pantalla de inicio, tres dificultades, niveles con mapas de obstáculos y récord guardado.

## Cómo ejecutarlo

Solo se necesita **Python 3** (incluye `tkinter`; no hay que instalar nada más).

```
python snake.py
```

## Pantalla de inicio

Se maneja con el **mouse** (pasar y hacer clic) o con el **teclado**.

| Opción | Qué hace |
|--------|----------|
| Jugar | Empieza una partida nueva |
| Dificultad | Cambia la velocidad: Fácil, Normal o Difícil |
| Instrucciones | Muestra los controles y las reglas |
| Salir | Cierra el juego |

También muestra el **mejor puntaje**, que se guarda en `record.txt`.

## Controles

| Tecla | Acción |
|-------|--------|
| Arriba / Abajo (o W / S) | Elegir una opción del menú |
| Enter o espacio | Aceptar la opción |
| Izquierda / Derecha (o A / D) | Cambiar la dificultad (sobre esa opción) |
| Flechas o W, A, S, D | Mover la serpiente |
| Espacio o P | Pausar / reanudar |
| R | Reiniciar la partida |
| Esc | Volver al menú |

## Reglas

- La serpiente avanza sola una casilla en cada turno.
- Al comer la comida (círculo blanco) crece una casilla y suma 10 puntos.
- Cada 50 puntos se sube de nivel: cambia el mapa y el juego se acelera un poco.
- Nivel 1 sin obstáculos; nivel 2, una barra; nivel 3, cuatro bloques; nivel 4, dos paredes; nivel 5 en adelante, un laberinto.
- La partida termina si la serpiente choca con una pared, un obstáculo o su propio cuerpo.
- No se puede girar en sentido contrario al actual.

## Pruebas

Las pruebas revisan las reglas del juego (movimiento, choques, comida, niveles y mapas) sin abrir ventanas:

```
python -m unittest discover -s pruebas -p "pruebas*.py" -v
```

## Estructura del repositorio

```
snake.py                          Juego completo (Paso 2)
avance_inicial/snake_avance1.py   Avance inicial (Paso 1)
diagramas/                        Diagramas de flujo, símbolos, casos de uso y componentes
pruebas/pruebas_logica.py         Diez pruebas automáticas de las reglas del juego
capturas/                         Imágenes de la interfaz del juego
.gitignore                        Evita subir record.txt y archivos temporales
```

## Diagramas de flujo

Símbolos usados y su función:

![Símbolos](diagramas/simbolos_diagrama_flujo.png)

![Flujo del programa](diagramas/flujo_programa.png)
![Flujo de una partida](diagramas/flujo_partida.png)
![Flujo de un turno](diagramas/flujo_turno.png)

## Relación entre los diagramas y el código

| Diseño | Dónde está en el código |
|--------|-------------------------|
| Motor del juego | Clase `Juego` |
| Serpiente, Comida, Puntaje | Atributos `cuerpo`, `comida` y `puntaje` de `Juego` |
| Caso de uso "Mover serpiente" | Método `Juego.turno()` |
| Caso de uso "Verificar colisión" | Método `Juego.hay_colision()` (pared, obstáculo y cuerpo) |
| Casos de uso "Comer comida", "Aumentar puntaje" y "Hacer crecer la serpiente" | Parte de `turno()` donde la cabeza llega a la comida |
| Subir de nivel y mapas con obstáculos | Métodos `Juego.pasar_nivel()` y función `crear_mapa()` |
| Caso de uso "Cambiar dirección" | Método `Juego.cambiar_direccion()` |
| Caso de uso "Pausar o reanudar" | Método `Juego.alternar_pausa()` |
| Casos de uso "Iniciar juego" y "Reiniciar partida" | Métodos `Juego.reiniciar()` y `Aplicacion.iniciar_partida()` |
| Controlador de entrada | Métodos `al_presionar_tecla()`, `al_hacer_clic()` y `al_mover_mouse()` |
| Temporizador | Método `Aplicacion.bucle()` (usa `after`) |
| Interfaz de pantalla | Métodos `dibujar_menu()`, `dibujar_instrucciones()`, `dibujar_juego()` y `dibujar_fin()` |
| Récord | Funciones `cargar_record()` y `guardar_record()` |

## Otros diagramas del diseño

![Casos de uso](diagramas/casos_de_uso.png)
![Componentes](diagramas/componentes.png)

## Imágenes de la interfaz

| Pantalla de inicio | Instrucciones | Nivel 3 | Fin de partida |
|---|---|---|---|
| ![Inicio](capturas/01_menu.png) | ![Instrucciones](capturas/03_instrucciones.png) | ![Nivel 3](capturas/06_nivel3.png) | ![Fin](capturas/10_fin.png) |
