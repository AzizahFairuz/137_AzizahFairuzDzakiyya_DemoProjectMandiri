import pygame
from pygame.locals import *
import random
import sys

pygame.init()

#  WINDOW
width = 500
height = 500
screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("motor racing")

#  WARNA
gray = (100, 100, 100)
black = (0, 0, 0)
red = (200, 0, 0)
white = (255, 255, 255)
yellow = (255, 232, 0)


# PENGATURAN
speed = 2
score = 0
game_over = False

# ukuran garis jalan
marker_width = 10
marker_height = 50

# jalan
road = (100, 0, 300, height)
left_edge_marker = (95, 0, marker_width, height)
right_edge_marker = (390, 0, marker_width, height)

# jalur
left_lane = 150
center_lane = 250
right_lane = 350
lanes = [left_lane, center_lane, right_lane]

# animasi jalan
lane_marker_move_y = 0

#CLASS
class Vehicle(pygame.sprite.Sprite):
    # class induk (parent)
    def __init__(self, image, x, y):
        super().__init__()

        # resize gambar biar konsisten
        image_scale = 80 / image.get_rect().width
        new_width = int(image.get_rect().width * image_scale)
        new_height = int(image.get_rect().height * image_scale)

        self.image = pygame.transform.scale(image, (new_width, new_height))
        self.rect = self.image.get_rect()
        self.rect.center = [x, y]

class PlayerVehicle(Vehicle):
    # inheritance dari Vehicle
    def __init__(self, x, y):
        image = pygame.image.load("images/motor.png")
        super().__init__(image, x, y)

#OBJECT
player_x = 250
player_y = 400

player_group = pygame.sprite.Group()
player = PlayerVehicle(player_x, player_y)
player_group.add(player)

# kendaraan lain
image_filenames = ["pickup_truck.png", "semi_trailer.png", "taxi.png", "van.png"]
vehicle_images = []

#tambahrumput
grass = pygame.image.load("images/grass.png")
grass = pygame.transform.scale(grass, (width, height))

for filename in image_filenames:
    img = pygame.image.load("images/" + filename)
    vehicle_images.append(img)

vehicle_group = pygame.sprite.Group()

# gambar tabrakan
crash = pygame.image.load("images/crash.png").convert_alpha()
crash = pygame.transform.scale(crash, (100, 100))
crash_rect = crash.get_rect()

#FUNGSI
def draw_road():
    # gambar jalan
    screen.blit(grass, (0, 0))
    pygame.draw.rect(screen, gray, road)
    pygame.draw.rect(screen, yellow, left_edge_marker)
    pygame.draw.rect(screen, yellow, right_edge_marker)

def draw_lane_markers(lane_marker_move_y, speed):
    # animasi garis jalan
    lane_marker_move_y += speed * 2

    if lane_marker_move_y >= marker_height * 2:
        lane_marker_move_y = 0

    for y in range(marker_height * -2, height, marker_height * 2):
        pygame.draw.rect(screen, white,
                         (left_lane + 45, y + lane_marker_move_y, marker_width, marker_height))
        pygame.draw.rect(screen, white,
                         (center_lane + 45, y + lane_marker_move_y, marker_width, marker_height))

    return lane_marker_move_y

def add_vehicle():
    # tambah kendaraan musuh
    if len(vehicle_group) < 2:
        add = True
        for v in vehicle_group:
            if v.rect.top < v.rect.height * 1.5:
                add = False

        if add:
            lane = random.choice(lanes)
            image = random.choice(vehicle_images)
            vehicle = Vehicle(image, lane, height / -2)
            vehicle_group.add(vehicle)

def move_vehicle(vehicle_group, speed, score):
    # gerakan kendaraan
    for v in vehicle_group:
        v.rect.y += speed

        if v.rect.top >= height:
            v.kill()
            score += 1

            # naikkan kecepatan tiap 5 score
            if score > 0 and score % 5 == 0:
                speed += 1

    return speed, score

def draw_score(score):
    # tampilkan score
    font = pygame.font.Font(None, 20)
    text = font.render(f"score: {score}", True, white)
    screen.blit(text, (10, height - 30))

def check_side_collision(player, vehicle_group, event, game_over):
    # tabrakan samping
    for v in vehicle_group:
        if pygame.sprite.collide_rect(player, v):
            game_over = True

            if event.key == K_LEFT:
                player.rect.left = v.rect.right
            elif event.key == K_RIGHT:
                player.rect.right = v.rect.left

            crash_rect.center = player.rect.center

    return game_over

def check_front_collision(player, vehicle_group, game_over):
    # tabrakan depan
    if pygame.sprite.spritecollide(player, vehicle_group, True):
        game_over = True
        crash_rect.center = player.rect.center

    return game_over

def show_game_over():
    # tampilkan game over
    screen.blit(crash, crash_rect)

    pygame.draw.rect(screen, red, (0, 50, width, 100))

    font = pygame.font.Font(None, 24)
    text = font.render("ANDA KALAH - main lagi? (y/n)", True, white)
    rect = text.get_rect(center=(width / 2, 100))
    screen.blit(text, rect)

def show_menu():
    screen.fill(black)

    font_big = pygame.font.Font("fonts/racing.ttf", 50)
    font_small = pygame.font.Font("fonts/racing.ttf", 25)

    title = font_big.render("MOTOR RACING", True, yellow)
    play_text = font_small.render("TEKAN SPASI UNTUK BERMAIN", True, white)

    # bikin posisi otomatis di tengah
    title_rect = title.get_rect(center=(width / 2, height / 2 - 60))
    play_rect = play_text.get_rect(center=(width / 2, height / 2 + 30))

    screen.blit(title, title_rect)
    screen.blit(play_text, play_rect)

#GAME LOOP
clock = pygame.time.Clock()
fps = 60
running = True
menu = True

while running:
    clock.tick(fps)

    if menu:
        show_menu()

        for event in pygame.event.get():
            if event.type == QUIT:
                running = False
            if event.type == KEYDOWN:
                if event.key == K_SPACE:
                    menu = False  # mulai game

        pygame.display.update()
        continue

    for event in pygame.event.get():
        if event.type == QUIT:
            running = False

        if event.type == KEYDOWN:
            if event.key == K_LEFT and player.rect.center[0] > left_lane:
                player.rect.x -= 100
            elif event.key == K_RIGHT and player.rect.center[0] < right_lane:
                player.rect.x += 100

            # cek tabrakan samping
            game_over = check_side_collision(player, vehicle_group, event, game_over)
    draw_road()

    # animasi jalan
    lane_marker_move_y = draw_lane_markers(lane_marker_move_y, speed)
    player_group.draw(screen)
    add_vehicle()

    # gerakan kendaraan
    speed, score = move_vehicle(vehicle_group, speed, score)
    vehicle_group.draw(screen)
    draw_score(score)

    # cek tabrakan depan
    game_over = check_front_collision(player, vehicle_group, game_over)
    if game_over:
        show_game_over()

    pygame.display.update()

    # RESET GAME
    while game_over:
        clock.tick(fps)

        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()

            if event.type == KEYDOWN:
                if event.key == K_y:
                    game_over = False
                    speed = 2
                    score = 0
                    vehicle_group.empty()
                    player.rect.center = [player_x, player_y]

                elif event.key == K_n:
                    pygame.quit()
                    sys.exit()

pygame.quit()
sys.exit()