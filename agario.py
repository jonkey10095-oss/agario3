from math import hypot
from socket import *
import pygame
from pygame import *
from threading import Thread
from random import randint, choice

# Ініціалізація мережі
sock = socket(AF_INET, SOCK_STREAM)
sock.connect(("5.tcp.eu.ngrok.io", 29958))

raw_data = sock.recv(64).decode().strip().replace('|', '')
my_data = list(map(int, raw_data.split(',')))

my_id = my_data[0]
my_player = my_data[1:]
sock.setblocking(False)

init()
win = display.set_mode((700, 700))
clock = time.Clock()
f = font.Font(None, 50)

# Завантаження скінів тільки для тебе
skin_files = ["player.jpg", "player2.jpg", "player3.jpg", "player4.jpg", "player5.jpg", "player6.jpg"]
all_skins = [pygame.image.load(name).convert_alpha() for name in skin_files]
my_skin = choice(all_skins)

# Словник для кольорів ворогів (замість скінів)
players_colors = {}

def get_circle_surface(img, radius):
    diam = radius * 2
    res = Surface((diam, diam), SRCALPHA)
    draw.circle(res, (255, 255, 255), (radius, radius), radius)
    temp = transform.smoothscale(img, (diam, diam))
    res.blit(temp, (0, 0), special_flags=BLEND_RGBA_MIN)
    return res

all_players = []
running = True
lose = False

def receive_data():
    global all_players, running, lose
    while running:
        try:
            data = sock.recv(4096).decode().strip()
            if data == "LOSE":
                lose = True
            elif data:
                parts = data.strip('|').split('|')
                all_players = [list(map(int, p.split(','))) for p in parts if len(p.split(',')) == 4]
        except:
            pass

Thread(target=receive_data, daemon=True).start()

class Eat():
    def __init__(self, x, y, r, c):
        self.x = x
        self.y = y
        self.radius = r
        self.color = c

    def check_collision(self, player_x, player_y, player_r):
        dx = self.x - player_x
        dy = self.y - player_y
        return hypot(dx, dy) <= self.radius + player_r

eats = [Eat(randint(-2000, 2000),
            randint(-2000, 2000),
            10,
            (randint(0, 255), randint(0, 255), randint(0, 255))) for i in range(300)]

while running:
    for e in event.get():
        if e.type == QUIT:
            running = False

    win.fill((255, 255, 255))
    scale = max(0.3, min(50 / my_player[2], 1.5))

    # Малюємо їжу
    to_remove = []
    for eat in eats:
        if eat.check_collision(my_player[0], my_player[1], my_player[2]):
            to_remove.append(eat)
            my_player[2] += int(eat.radius * 0.2)
        else:
            sx = int((eat.x - my_player[0]) * scale + 350)
            sy = int((eat.y - my_player[1]) * scale + 350)
            draw.circle(win, eat.color, (sx, sy), int(eat.radius * scale))

    for eat in to_remove:
        eats.remove(eat)

    # МАЛЮЄМО ІНШИХ ГРАВЦІВ (тепер без фото)
    for p in all_players:
        p_id, px, py, pr = p
        if p_id != my_id:
            # Призначаємо випадковий колір ворогу, якщо його ще немає
            if p_id not in players_colors:
                players_colors[p_id] = (randint(50, 200), randint(50, 200), randint(50, 200))

            p_size = int(pr * scale)
            if p_size > 0:
                enemy_sx = int((px - my_player[0]) * scale + 350)
                enemy_sy = int((py - my_player[1]) * scale + 350)
                # Малюємо просто коло замість картинки
                draw.circle(win, players_colors[p_id], (enemy_sx, enemy_sy), p_size)

    # МАЛЮЄМО ТЕБЕ (з фотографією)
    my_r = int(my_player[2] * scale)
    if my_r > 0:
        circle_me = get_circle_surface(my_skin, my_r)
        win.blit(circle_me, (350 - my_r, 350 - my_r))

    if lose:
        t = f.render("Ти програв!", 1, (244, 0, 0))
        win.blit(t, (300, 400))

    display.update()
    clock.tick(60)

    if not lose:
        keys = key.get_pressed()
        if keys[K_w]: my_player[1] -= 15
        if keys[K_s]: my_player[1] += 15
        if keys[K_a]: my_player[0] -= 15
        if keys[K_d]: my_player[0] += 15

        try:
            msg = f"{my_id},{my_player[0]}, {my_player[1]}, {my_player[2]}"
            sock.send(msg.encode())
        except:
            pass
quit()