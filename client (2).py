
from math import hypot, radians, cos, sin
from socket import socket, AF_INET, SOCK_STREAM
from pygame import *
from threading import Thread
from random import randint
from launcher import ConnectWindow

# =========================
# ПОДКЛЮЧЕНИЕ
# =========================

win = ConnectWindow()
win.mainloop()

name = win.name
port = win.port
host = win.host

sock = socket(AF_INET, SOCK_STREAM)
sock.connect((host, port))

my_data = list(map(int, sock.recv(64).decode().strip().split(',')))
my_id = my_data[0]
my_player = my_data[1:]

sock.setblocking(False)

# =========================
# PYGAME
# =========================

init()
window = display.set_mode((1000, 1000))
display.set_caption("Arena")

clock = time.Clock()

f = font.Font(None, 50)
name_font = font.Font(None, 20)

all_players = []
running = True
lose = False

MAP_RADIUS = 2000

# =========================
# МОДЕЛЬ ИГРОКА
# =========================

def draw_player_model(surface, x, y, radius, color, scale, weapon="spear"):

    r = max(5, int(radius * scale))

    # Тело
    draw.circle(surface, color, (x, y), r)

    draw.circle(
        surface,
        (40, 40, 40),
        (x, y),
        r,
        max(1, int(r * 0.06))
    )

    # Шлем
    helmet_color = (130, 130, 145)

    draw.arc(
        surface,
        helmet_color,
        (x-r, y-r, r*2, r*2),
        radians(0),
        radians(180),
        max(2, int(r * 0.2))
    )

    draw.line(
        surface,
        (65, 65, 75),
        (x-r, y),
        (x+r, y),
        max(2, int(r * 0.15))
    )

    # Блик шлема
    draw.line(
        surface,
        (210, 210, 220),
        (x-r//2, y-r//2),
        (x+r//4, y-r//2),
        max(1, int(r * 0.08))
    )

    # =========================
    # ОРУЖИЕ
    # =========================

    start = (
        x + int(r * 0.5),
        y + int(r * 0.3)
    )

    end = (
        x + int(r * 2.2),
        y - int(r * 1.5)
    )

    # Древко
    draw.line(
        surface,
        (105, 65, 35),
        start,
        end,
        max(2, int(r * 0.13))
    )

    if weapon == "axe":

        # Лезвие топора
        blade = [
            end,
            (end[0] + int(r * 0.9), end[1] - int(r * 0.5)),
            (end[0] + int(r * 0.8), end[1] + int(r * 0.6)),
            (end[0] + int(r * 0.2), end[1] + int(r * 0.4))
        ]

        draw.polygon(
            surface,
            (160, 165, 175),
            blade
        )

        draw.polygon(
            surface,
            (65, 65, 75),
            blade,
            max(1, int(r * 0.05))
        )

    else:

        # Наконечник копья
        draw.polygon(
            surface,
            (190, 195, 205),
            [
                end,
                (end[0] - int(r * 0.3), end[1] + int(r * 0.1)),
                (end[0] + int(r * 0.1), end[1] + int(r * 0.3))
            ]
        )


# =========================
# ДЕКОРАТИВНЫЕ ЧЕЛОВЕЧКИ
# =========================

decorations = []

for _ in range(150):

    angle = randint(0, 360)
    distance = randint(MAP_RADIUS + 100, MAP_RADIUS + 1000)

    x = int(cos(radians(angle)) * distance)
    y = int(sin(radians(angle)) * distance)

    color = (
        randint(50, 255),
        randint(50, 255),
        randint(50, 255)
    )

    decorations.append((x, y, color))


# =========================
# ПОЛУЧЕНИЕ ДАННЫХ
# =========================

def receive_data():

    global all_players, running, lose

    while running:

        try:

            data = sock.recv(4096).decode().strip()

            if data == "LOSE":
                lose = True

            elif data:

                parts = data.strip('|').split('|')

                all_players = [
                    list(map(int, p.split(',')[:4])) + [p.split(',')[4]]
                    for p in parts
                    if len(p.split(',')) == 5
                ]

        except:
            pass


Thread(target=receive_data, daemon=True).start()


# =========================
# ЕДА
# =========================

class Eat:

    def __init__(self, x, y, r, c):
        self.x = x
        self.y = y
        self.radius = r
        self.color = c

    def check_collision(self, player_x, player_y, player_r):

        dx = self.x - player_x
        dy = self.y - player_y

        return hypot(dx, dy) <= self.radius + player_r


eats = []

for _ in range(300):

    while True:

        x = randint(-MAP_RADIUS, MAP_RADIUS)
        y = randint(-MAP_RADIUS, MAP_RADIUS)

        if hypot(x, y) <= MAP_RADIUS:
            break

    eats.append(
        Eat(
            x,
            y,
            10,
            (
                randint(0, 255),
                randint(0, 255),
                randint(0, 255)
            )
        )
    )


# =========================
# ИГРОВОЙ ЦИКЛ
# =========================

while running:

    for e in event.get():

        if e.type == QUIT:
            running = False

    window.fill((0, 0, 0))

    scale = max(0.3, min(50 / my_player[2], 1.5))

    # =========================
    # ДВИЖЕНИЕ
    # =========================

    if not lose:

        keys = key.get_pressed()
        speed = 15

        if keys[K_w]:
            my_player[1] -= speed

        if keys[K_s]:
            my_player[1] += speed

        if keys[K_a]:
            my_player[0] -= speed

        if keys[K_d]:
            my_player[0] += speed

        # Ограничение карты
        distance = hypot(my_player[0], my_player[1])
        max_distance = MAP_RADIUS - my_player[2]

        if distance > max_distance and distance > 0:

            factor = max_distance / distance

            my_player[0] = int(my_player[0] * factor)
            my_player[1] = int(my_player[1] * factor)

    # =========================
    # КАМЕРА
    # =========================

    map_x = int(500 - my_player[0] * scale)
    map_y = int(500 - my_player[1] * scale)

    # Игровая область
    draw.circle(
        window,
        (240, 240, 240),
        (map_x, map_y),
        int(MAP_RADIUS * scale)
    )

    # =========================
    # ДЕКОРАТИВНЫЕ ЧЕЛОВЕЧКИ
    # =========================

    for x, y, color in decorations:

        sx = int((x - my_player[0]) * scale + 500)
        sy = int((y - my_player[1]) * scale + 500)

        if -50 < sx < 1050 and -50 < sy < 1050:

            size = max(2, int(5 * scale))

            draw.circle(
                window,
                color,
                (sx, sy - int(10 * scale)),
                size
            )

            draw.line(
                window,
                color,
                (sx, sy - 5),
                (sx, sy + 10),
                max(1, int(3 * scale))
            )

            draw.line(
                window,
                color,
                (sx - 8, sy),
                (sx + 8, sy),
                max(1, int(3 * scale))
            )

            draw.line(
                window,
                color,
                (sx, sy + 10),
                (sx - 6, sy + 20),
                max(1, int(3 * scale))
            )

            draw.line(
                window,
                color,
                (sx, sy + 10),
                (sx + 6, sy + 20),
                max(1, int(3 * scale))
            )

    # =========================
    # ГРАНИЦА
    # =========================

    draw.circle(
        window,
        (40, 40, 40),
        (map_x, map_y),
        int(MAP_RADIUS * scale),
        5
    )

    # =========================
    # ДРУГИЕ ИГРОКИ
    # =========================

    for p in all_players:

        if p[0] == my_id:
            continue

        sx = int((p[1] - my_player[0]) * scale + 500)
        sy = int((p[2] - my_player[1]) * scale + 500)

        # Второй игрок получает топор
        if p[0] == 2:
            weapon = "axe"
        else:
            weapon = "spear"

        draw_player_model(
            window,
            sx,
            sy,
            p[3],
            (255, 0, 0),
            scale,
            weapon
        )

        name_text = name_font.render(
            p[4],
            True,
            (0, 0, 0)
        )

        window.blit(name_text, (sx, sy))

    # =========================
    # МОЙ ИГРОК
    # =========================

    draw_player_model(
        window,
        500,
        500,
        my_player[2],
        (0, 255, 0),
        scale,
        "spear"
    )

    # =========================
    # ЕДА
    # =========================

    to_remove = []

    for eat in eats:

        if eat.check_collision(
            my_player[0],
            my_player[1],
            my_player[2]
        ):

            to_remove.append(eat)
            my_player[2] += int(eat.radius * 0.2)

        else:

            sx = int((eat.x - my_player[0]) * scale + 500)
            sy = int((eat.y - my_player[1]) * scale + 500)

            draw.circle(
                window,
                eat.color,
                (sx, sy),
                max(1, int(eat.radius * scale))
            )

    for eat in to_remove:
        eats.remove(eat)

    # =========================
    # ПРОИГРЫШ
    # =========================

    if lose:

        t = f.render(
            'U lose!',
            True,
            (244, 0, 0)
        )

        window.blit(t, (400, 500))

    # =========================
    # ОБНОВЛЕНИЕ
    # =========================

    display.update()
    clock.tick(60)

    # =========================
    # ОТПРАВКА СЕРВЕРУ
    # =========================

    if not lose:

        try:

            msg = f"{my_id},{my_player[0]},{my_player[1]},{my_player[2]},{name}"

            sock.send(msg.encode())

        except:
            pass


# =========================
# ЗАВЕРШЕНИЕ
# =========================

running = False
sock.close()
quit()
