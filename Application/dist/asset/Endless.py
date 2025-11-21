#Import Pygame
import pygame
import random
import os
from pygame import mixer
from spritesheet import SpriteSheet
from enemy import Enemy
#Inisialisasi pygame
mixer.init()
pygame.init()

#Ukuran Layar
SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600

#Game Window
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Until Up")

#Framerate
clock = pygame.time.Clock()
FPS = 40

#Load Music And Sound
pygame.mixer.music.load("asset/blue.mp3")
pygame.mixer.music.set_volume(0.2)
pygame.mixer.music.play(-1, 0.0)
jump_fx = pygame.mixer.Sound("asset/jump.mp3")
jump_fx.set_volume(0.5)
death_fx = pygame.mixer.Sound("asset/game_over.mp3")
death_fx.set_volume(0.5)

#Game Variables
SCROLL_THRESH = 200
Gravitasi = 1
MAX_PLATFORM = 10
scroll = 0
bg_scroll = 0
game_over = False
score = 0
fade_counter = 0
if os.path.exists("score.txt"):
    with open("score.txt", "r") as file:
        high_score = int(file.read())
else:
    high_score = 0
#high_score = 0

#Warna
white = (255,255,255)
grey =  (128,128,128)
black = (0, 0, 0)
panel = (0, 0, 0)


#Font
font_small = pygame.font.SysFont("Lucida Sans", 20)
font_big = pygame.font.SysFont("Lucida Sans", 24)

#Memanggil Gambar
alien_image = pygame.image.load("asset/alien.png").convert_alpha()
bg_image = pygame.image.load("asset/bg.png").convert_alpha()
platform_image = pygame.image.load("asset/land.png").convert_alpha()
new_icon = pygame.image.load("asset/alien.png").convert_alpha()
pygame.display.set_icon(new_icon)
#spritesheet ufo
ufo_img = pygame.image.load("asset/ufo2.png").convert_alpha()
ufo_sheet = SpriteSheet(ufo_img)

#Function for text on screen
def draw_text(text, font, text_col, x, y):
    img = font.render(text, True, text_col)
    screen.blit(img, (x, y))
#function for drawing info panel
def draw_panel():
    pygame.draw.rect(screen, panel, (0, 0, SCREEN_WIDTH, 30))
    pygame.draw.line(screen, white, (0, 30), (SCREEN_WIDTH, 30), 2)
    draw_text('SCORE ' + str(score), font_small, white, 10, 5)
#Bg Function
def draw_bg(scroll):
    screen.blit(bg_image, (0, 0 + bg_scroll))
    screen.blit(bg_image, (0, -500 + bg_scroll))

#Player Class
class Player():
    def __init__(self, x, y):
        self.image = pygame.transform.scale(alien_image, (45,45))
        self.width = 25
        self.height = 40
        self.rect = pygame.Rect(0, 0, self.width, self.height)
        self.rect.center = (x,y)
        self.vel_y = 0
        self.flip = False

    def move(self):
        #Reset Variables
        scroll = 0
        dx = 0
        dy = 0
        #Keyboard Key
        key = pygame.key.get_pressed()
        if key[pygame.K_a]:
            dx = -10
            self.flip = True
        if key[pygame.K_d]:
            dx = 10
            self.flip = False

        # Gravitasi
        self.vel_y += Gravitasi
        dy += self.vel_y

        #Collision with the screen
        if self.rect.left + dx < 0:
            dx = -self.rect.left
        if self.rect.right + dx > SCREEN_WIDTH:
            dx = SCREEN_WIDTH - self.rect.right

        #Check Collision With Platform
        for platform in platform_group:
            #Naik di arah y
            if platform.rect.colliderect(self.rect.x, self.rect.y + dy, self.width, self.height ):
                #Check if above platform
                if self.rect.bottom < platform.rect.centery:
                    if self.vel_y > 0:
                        self.rect.bottom = platform.rect.top
                        dy = 0
                        self.vel_y = -18
                        jump_fx.play()

        #Check if the player bounce to the top of the screen
        if self.rect.top <= SCROLL_THRESH:
            #If player Jumping
            if self.vel_y < 0:
                scroll = -dy

        #Update Rectangle Posisiton
        self.rect.x += dx
        self.rect.y += dy + scroll

        #update mask
        self.mask = pygame.mask.from_surface(self.image)

        return scroll

    def draw(self):
        screen.blit(pygame.transform.flip(self.image, self.flip, False), (self.rect.x - 12, self.rect.y - 5))

#Platform Class
class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, width, moving):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.transform.scale(platform_image, (width, 30))
        self.moving = moving
        self.move_counter = random.randint(0, 50)
        self.direction = random.choice([-1, 1])
        self.speed = random.randint(1, 2)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

    def update(self, scroll):
        #Moving Platform side to side if it is a moving platform
        if self.moving == True:
            self.move_counter += 1
            self.rect.x += self.direction * self.speed

        #change platform direction if it has move fully or hit a wall
        if self.move_counter >= 100 or self.rect.left < 0 or self.rect.right > SCREEN_WIDTH:
            self.direction *= -1
            self.move_counter = 0


        #Update Platform Vertical Position
        self.rect.y += scroll

        #Check if platform has gone off the screen
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()
#Player
alien = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 150)

#Sprite group
platform_group = pygame.sprite.Group()
enemy_group = pygame.sprite.Group()

#Buat platform awal
platform = Platform(SCREEN_WIDTH // 2 - 50, SCREEN_HEIGHT - 50, 150, False)
platform_group.add(platform)



#Loop untuk memanggil game
run = True
while run:

    clock.tick(FPS)

    if score >= 300:
    # Meningkatkan FPS menjadi 90
        FPS = 50
    else:
        if score >= 600 :
            FPS = 60
        else:
            if score >= 900 :
                FPS = 70
            else:
                if score >= 1200 :
                    FPS = 80

    if game_over == False:
        scroll = alien.move()

        #Memanggil Background
        bg_scroll += scroll
        if bg_scroll >= 500:
            bg_scroll = 0
        draw_bg(bg_scroll)

        #Scroll Sementara
        #pygame.draw.line(screen, white, (0, SCROLL_THRESH), (SCREEN_WIDTH, SCROLL_THRESH))

        #Generate Platform
        if len(platform_group) < MAX_PLATFORM:
            p_w = random.randint(40, 60)
            p_x = random.randint(0, SCREEN_WIDTH - p_w)
            p_y = platform.rect.y - random.randint(80, 120)
            p_type = random.randint(1,2)
            if p_type == 1 and score > 1000:
                p_moving = True
            else:
                p_moving = False
            platform = Platform(p_x, p_y, p_w, p_moving)
            platform_group.add(platform)

        #update Platform
        platform_group.update(scroll)

        #Generate Enemy
        if len(enemy_group) == 0 and score > 1500:
            enemy = Enemy(SCREEN_WIDTH, 100, ufo_sheet, 1.5)
            enemy_group.add(enemy)

        #Update Enemies
        enemy_group.update(scroll, SCREEN_WIDTH)

        #update score
        if scroll > 0:
        # Batasi pertumbuhan skor dengan maksimum tertentu
            score += min(scroll, 20)  # Pertumbuhan maksimum adalah 10

        # Draw Line at previous high score
        pygame.draw.line(screen, white, (0, score - high_score + SCROLL_THRESH),
                             (SCREEN_WIDTH, score - high_score + SCROLL_THRESH), 3)
        draw_text("HIGH SCORE", font_small, white, SCREEN_WIDTH - 130, score - high_score + SCROLL_THRESH)

        #menggambar sprite
        platform_group.draw(screen)
        enemy_group.draw(screen)
        alien.draw()
        #draw panel
        draw_panel()

        #Check Game Over
        if alien.rect.top > SCREEN_HEIGHT:
            game_over = True
            death_fx.play()
        #Check for collision with enemies
        if pygame.sprite.spritecollide(alien, enemy_group, False):
            if pygame.sprite.spritecollide(alien, enemy_group, False, pygame.sprite.collide_mask):
                game_over = True
                death_fx.play()
    else:
        #Menghentikan musik saat game over
        pygame.mixer.music.stop()

        if fade_counter < SCREEN_WIDTH:
            fade_counter += 5
            pygame.draw.rect(screen, black, (0, 0, fade_counter, SCREEN_HEIGHT / 2))
            pygame.draw.rect(screen, black, (SCREEN_WIDTH - fade_counter, SCREEN_HEIGHT / 2, SCREEN_WIDTH, SCREEN_HEIGHT / 2))
        else:
            draw_text("GAME OVER!", font_big, white, 130, 200)
            draw_text("SCORE: " + str(score), font_big, white, 130, 250)
            draw_text("PRESS SPACE TO PLAY AGAIN", font_big, white, 40, 300)
            #Update High Score
            if score > high_score:
                high_score = score
                with open("score.txt", "w") as file:
                    file.write(str(high_score))
            key = pygame.key.get_pressed()
            if key[pygame.K_SPACE]:
                #reset variables
                game_over = False
                score = 0
                scroll = 0
                fade_counter = 0
                #Reposition Alien
                alien.rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT - 150)
                #Reset Enemy
                enemy_group.empty()
                #Reset Platform
                platform_group.empty()
                platform = Platform(SCREEN_WIDTH // 2 - 50, SCREEN_HEIGHT - 50, 150, False)
                platform_group.add(platform)
                pygame.mixer.music.play(-1, 0.0)
                FPS = 40

    #Event Handler
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            if score > high_score:
                high_score = score
                with open("score.txt", "w") as file:
                    file.write(str(high_score))
            run = False

    #Update Asset / Gambar / Layar
    pygame.display.update()

pygame.quit()
