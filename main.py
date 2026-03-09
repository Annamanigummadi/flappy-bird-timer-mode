import pygame
import random
import sys
from pygame.locals import *
import time

# Initialize pygame
pygame.init()

# Screen
SCREENWIDTH = 400
SCREENHEIGHT = 600
SCREEN = pygame.display.set_mode((SCREENWIDTH, SCREENHEIGHT))
pygame.display.set_caption("Flappy Bird Timer Mode")

# Load images
def load_image(path):
    try:
        return pygame.image.load(path).convert_alpha()
    except:
        print(f"Error: {path} not found!")
        sys.exit()

BACKGROUND = load_image('gallery/images/background.png')
PLAYER = load_image('gallery/images/bird.png')
PIPE = load_image('gallery/images/pipe.png')
BASE = load_image('gallery/images/base.png')
MESSAGE = load_image('gallery/images/message.png')
HEART = load_image('gallery/images/heart.png')
TIME_IMG = load_image('gallery/images/Time.png')  # Time display image at top

# Ground
GROUNDY = SCREENHEIGHT - BASE.get_height()

# Score images
NUMBER_IMG = {i: load_image(f'gallery/images/{i}.png') for i in range(0, 10)}

# Audio
WING_SOUND = pygame.mixer.Sound('gallery/audio/wing.wav')
HIT_SOUND = pygame.mixer.Sound('gallery/audio/hit.wav')
DIE_SOUND = pygame.mixer.Sound('gallery/audio/die.wav')
POINT_SOUND = pygame.mixer.Sound('gallery/audio/point.wav')
SWOOSH_SOUND = pygame.mixer.Sound('gallery/audio/swoosh.wav')

# Game variables
FPS = 32
CLOCK = pygame.time.Clock()
PIPE_GAP = 150
PIPE_VEL_X = -4
MAX_LIVES = 3

# Create pipes
def get_random_pipe():
    pipe_height = PIPE.get_height()
    gap_min = 50 + PIPE_GAP // 2
    gap_max = SCREENHEIGHT - BASE.get_height() - 50 - PIPE_GAP // 2
    gap_y = random.randint(gap_min, gap_max)
    upperPipe = {'x': SCREENWIDTH + 10, 'y': gap_y - PIPE_GAP//2 - pipe_height}
    lowerPipe = {'x': SCREENWIDTH + 10, 'y': gap_y + PIPE_GAP//2}
    return upperPipe, lowerPipe

# Show score
def show_score(score):
    x = SCREENWIDTH - 50
    y = 10
    for digit in str(score)[::-1]:
        img = NUMBER_IMG.get(int(digit))
        if img:
            SCREEN.blit(img, (x, y))
            x -= img.get_width() + 2

# Show lives
def show_lives(lives):
    for i in range(lives):
        SCREEN.blit(HEART, (10 + i*(HEART.get_width()+5), 10))

# Show timer
def show_timer(start_time, countdown):
    elapsed = int(time.time() - start_time)
    remaining = max(countdown - elapsed, 0)
    font = pygame.font.SysFont('Arial', 24)
    timer_surf = font.render(f"{remaining//60}:{remaining%60:02d}", True, (255,255,255))
    SCREEN.blit(timer_surf, (SCREENWIDTH//2 - timer_surf.get_width()//2, 10))
    return remaining

# Welcome screen
def welcome_screen():
    while True:
        # Draw background
        bg_width = BACKGROUND.get_width()
        for i in range(0, SCREENWIDTH, bg_width):
            SCREEN.blit(BACKGROUND, (i, 0))
        # Draw message
        SCREEN.blit(MESSAGE, ((SCREENWIDTH-MESSAGE.get_width())//2, (SCREENHEIGHT-MESSAGE.get_height())//2))
        # Draw base
        base_width = BASE.get_width()
        for i in range(0, SCREENWIDTH, base_width):
            SCREEN.blit(BASE, (i, GROUNDY))
        pygame.display.update()
        CLOCK.tick(FPS)
        for event in pygame.event.get():
            if event.type == QUIT or (event.type==KEYDOWN and event.key==K_ESCAPE):
                pygame.quit()
                sys.exit()
            if event.type==KEYDOWN and (event.key==K_SPACE or event.key==K_UP):
                SWOOSH_SOUND.play()
                return

# Time selection screen using UP/DOWN keys
def select_time():
    options = [5, 10, 15, 20, 25]  # minutes
    idx = 0  # default selection
    while True:
        # Draw background
        bg_width = BACKGROUND.get_width()
        for i in range(0, SCREENWIDTH, bg_width):
            SCREEN.blit(BACKGROUND, (i, 0))
        # Draw base
        base_width = BASE.get_width()
        for i in range(0, SCREENWIDTH, base_width):
            SCREEN.blit(BASE, (i, GROUNDY))
        # Draw Time.png at top
        SCREEN.blit(TIME_IMG, ((SCREENWIDTH - TIME_IMG.get_width())//2, 50))
        # Draw selected time highlight
        font = pygame.font.SysFont('Arial', 28)
        sel_text = font.render(f"Selected: {options[idx]} min", True, (255, 255, 0))
        SCREEN.blit(sel_text, (SCREENWIDTH//2 - sel_text.get_width()//2, 150))
        pygame.display.update()
        CLOCK.tick(FPS)

        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            if event.type == KEYDOWN:
                if event.key == K_UP:
                    idx = (idx - 1) % len(options)
                    SWOOSH_SOUND.play()
                elif event.key == K_DOWN:
                    idx = (idx + 1) % len(options)
                    SWOOSH_SOUND.play()
                elif event.key == K_RETURN or event.key == K_SPACE:
                    SWOOSH_SOUND.play()
                    return options[idx] * 60  # return seconds

# Main game
def mainGame(countdown):
    score = 0
    lives = MAX_LIVES
    start_time = time.time()
    playerX = int(SCREENWIDTH/5)
    playerY = int((SCREENHEIGHT-PLAYER.get_height())/2)
    playerVelY = 0
    playerMaxVelY = 10
    playerMinVelY = -8
    playerAccY = 1

    pipe1, pipe2 = get_random_pipe(), get_random_pipe()
    upperPipes = [pipe1[0], pipe2[0]]
    lowerPipes = [pipe1[1], pipe2[1]]

    while True:
        for event in pygame.event.get():
            if event.type==QUIT:
                pygame.quit()
                sys.exit()
            if event.type==KEYDOWN and (event.key==K_SPACE or event.key==K_UP):
                playerVelY = playerMinVelY
                WING_SOUND.play()

        # Player movement
        playerVelY += playerAccY
        if playerVelY > playerMaxVelY:
            playerVelY = playerMaxVelY
        playerY += playerVelY

        # Move pipes
        for uPipe, lPipe in zip(upperPipes, lowerPipes):
            uPipe['x'] += PIPE_VEL_X
            lPipe['x'] += PIPE_VEL_X

        # Add new pipes
        if upperPipes[-1]['x'] < SCREENWIDTH - 200:
            newPipe = get_random_pipe()
            upperPipes.append(newPipe[0])
            lowerPipes.append(newPipe[1])

        # Remove offscreen pipes
        if upperPipes[0]['x'] < -PIPE.get_width():
            upperPipes.pop(0)
            lowerPipes.pop(0)
            score += 1
            POINT_SOUND.play()

        # Collisions
        collision = False
        if playerY + PLAYER.get_height() >= GROUNDY or playerY < 0:
            collision=True
        for uPipe,lPipe in zip(upperPipes, lowerPipes):
            if (playerX+PLAYER.get_width()>uPipe['x'] and playerX<uPipe['x']+PIPE.get_width() and
                playerY<uPipe['y']+PIPE.get_height()):
                collision=True
            if (playerX+PLAYER.get_width()>lPipe['x'] and playerX<lPipe['x']+PIPE.get_width() and
                playerY+PLAYER.get_height()>lPipe['y']):
                collision=True
        if collision:
            HIT_SOUND.play()
            lives -= 1
            if lives <= 0:
                DIE_SOUND.play()
                print("Game Over! Score:", score)
                return
            else:
                playerY = int((SCREENHEIGHT-PLAYER.get_height())/2)
                playerVelY = 0

        # Draw everything
        # Background
        bg_width = BACKGROUND.get_width()
        for i in range(0, SCREENWIDTH, bg_width):
            SCREEN.blit(BACKGROUND, (i,0))
        # Pipes
        for uPipe, lPipe in zip(upperPipes, lowerPipes):
            SCREEN.blit(PIPE, (uPipe['x'], uPipe['y']))
            SCREEN.blit(PIPE, (lPipe['x'], lPipe['y']))
        # Player
        SCREEN.blit(PLAYER, (playerX, playerY))
        # Base
        base_width = BASE.get_width()
        for i in range(0, SCREENWIDTH, base_width):
            SCREEN.blit(BASE, (i,GROUNDY))
        # Score
        show_score(score)
        # Lives
        show_lives(lives)
        # Timer
        remaining = show_timer(start_time, countdown)
        if remaining <= 0:
            DIE_SOUND.play()
            print("Time Up! Score:", score)
            return

        pygame.display.update()
        CLOCK.tick(FPS)

# Entry point
if __name__ == "__main__":
    while True:
        welcome_screen()
        countdown_time = select_time()  # select with UP/DOWN keys
        mainGame(countdown_time)