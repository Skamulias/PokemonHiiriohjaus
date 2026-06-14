import psutil
import pygetwindow as gw
from pynput import mouse
from pynput.keyboard import Key, Controller
import time
import pygame

game = "desmume"
gamearea_top_left = (0, 63) # klikattavan alueen vasen yläkulma (x,y)
gamearea_bottom_right = (960, 1087) # klikattavan alue  en oikea alakulma (x,y)
grid_size = int(16) # näkyvä peli alue on jaoteltu 32x32 kokoseen hilaan
squares = [] # hilan neliöitten tallennus piste
player_tile = int(9) # pelaaja hamo on aina kohdass (17,17)

#alustaa pygamen
pygame.init()

# tunnista onko pelipäällä
def is_game_runnig(game):
    # käy läpi prosessit
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            # etsii sovelluksen nimen
            if game.lower() in proc.info['name'].lower():
                print(f"{game} is runnning with PID: {proc.info['pid']}")
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    print(f"{game} is not running.")
    return False


# tunnistaa pelin ikkuna koon
def get_game_window_size(game):
    try:
        # etsi peli ikkuna
        window = gw.getWindowsWithTitle(game)[0]
        print(f"{game} window size (width x height): {window.width} x {window.height}")
        return window.width, window.height
    except IndexError:
        print(f"no window with title '{game}' found.")
        return None, None

# tunnistaa hiiren klikkauksen pelissä
def on_click(x, y, button, pressed):
    if pressed:
        active_window = gw.getActiveWindow()
        if active_window and game in active_window.title.lower():
            # Ikkunan sijainti näytöllä
            window_left = active_window.left
            window_top = active_window.top

            # Muutetaan koordinaatit ikkunan sisäisiksi
            relative_x = x - window_left
            relative_y = y - window_top

            # Tarkista, onko klikkaus ikkunan sisällä
            if 0 <= relative_x <= active_window.width and 0 <= relative_y <= active_window.height:
                if is_inside_gamearea(relative_x, relative_y):
                    print(f"Mouse clicked at relative coordinates ({relative_x}, {relative_y}) inside {active_window.title} using {button}")
                    x_tile, y_tile = get_square(relative_x, relative_y)
                    walk(x_tile,y_tile)




# tarkastaa onko pelialueen sisällä
def is_inside_gamearea(x, y):
    if (gamearea_top_left[0] <= x <= gamearea_bottom_right[0]) and (gamearea_top_left[1] <= y <= gamearea_bottom_right[1]):
        return True
    return False

# luo hilan
def gamearea_grid():
    x_pxl = gamearea_bottom_right[0] - gamearea_top_left[0]
    y_pxl = gamearea_bottom_right[1] - gamearea_top_left[1]

    x_size = x_pxl//grid_size
    y_size = y_pxl//grid_size
    print(x_pxl, y_pxl)

    for row in range(grid_size):
        for col in range(grid_size):
            # hilan neliöt nimetään rivin ja sarakkeen mukaan
            square_name = f"{row + 1},{col + 1}"

            # Neliön koordinaatit (x, y)
            top_left_x = col * x_size
            top_left_y = row * y_size
            bottom_right_x = top_left_x + x_size
            bottom_right_y = top_left_y + y_size

            # tiilen koordinaatit
            x_tile = row + 1
            y_tile = col + 1

            # Tallennetaan neliön nimi ja koordinaatit listaan
            squares.append({
                "name": square_name,
                "top_left": (top_left_x, top_left_y),
                "bottom_right": (bottom_right_x, bottom_right_y),
                "x_tile": x_tile,
                "y_tile": y_tile
            })

# printtaa hilan tiedot
def print_squares():
    for square in squares:
        print(f"{square['name']} - Top left: {square['top_left']}, Bottom right: {square['bottom_right']}")

# tarkastaa klikatun tiilen
def get_square(relative_x, relative_y):
    for square in squares:
        if square["top_left"][0] <= relative_x < square["bottom_right"][0] and square["top_left"][1] <= relative_y < square["bottom_right"][1]:
            print(square["name"])
            return square["x_tile"], square["y_tile"]

# kävelee
def walk(x_tile, y_tile):
    x_distance = player_tile - y_tile
    y_distance = player_tile - x_tile
    print(f"vertical distance: {x_distance}. horizontal distance: {y_distance}.")
    wait = 0.18


    if y_distance > 0: #liikkuu ylös
        if x_distance < 0: #liikkuu oikealle
            movement_key_presser(wait, abs(y_distance), Key.up)
            time.sleep(wait)
            movement_key_presser(wait, abs(x_distance), Key.right)
        if x_distance > 0: # liikkuu vasemmalle
            movement_key_presser(wait, abs(y_distance), Key.up)
            time.sleep(wait)
            movement_key_presser(wait, abs(x_distance), Key.left)
        if x_distance == 0:
            movement_key_presser(wait, abs(y_distance), Key.up)

    if y_distance < 0:  # liikkuu alas
        if x_distance < 0:  # liikkuu oikealle
            movement_key_presser(wait, abs(y_distance), Key.down)
            time.sleep(wait)
            movement_key_presser(wait, abs(x_distance), Key.right)
        if x_distance > 0:  # liikkuu vasemmalle
            movement_key_presser(wait, abs(y_distance), Key.down)
            time.sleep(wait)
            movement_key_presser(wait, abs(x_distance), Key.left)
        if x_distance == 0:
            movement_key_presser(wait, abs(y_distance), Key.down)

    if y_distance == 0:  # liikkuu alas
        if x_distance < 0:  # liikkuu oikealle
            movement_key_presser(wait, abs(x_distance), Key.right)
        if x_distance > 0:  # liikkuu vasemmalle
            movement_key_presser(wait, abs(x_distance), Key.left)



# pressess keys
def movement_key_presser(wait, distance, key):
    #näppäimistön ohjaaja
    keyboard = Controller()


    #liikuttaa hahamoa
    for i in range(distance):
        time.sleep(1)
        keyboard.press(key)
        print(f"{key} is pressed")
        time.sleep(wait)
        keyboard.release(key)





# main
if __name__ == '__main__':
    is_game_runnig(game)
    get_game_window_size(game)
    gamearea_grid()
    print_squares()
    with mouse.Listener(on_click=on_click) as listener:
        listener.join()

