import serial
import pygame
import math
import random

port = "COM3"
baud = 9600
width = 800
height = 600
center_pot = 580

black = (0, 0, 0)
white = (255, 255, 255)
gray = (200, 200, 200)
red = (255, 0, 0)
green = (0, 200, 0)
light_green = (0, 255, 0)

try:
	ser = serial.Serial(port, baud, timeout=0.01)
	print("Connected to", port)
except Exception:
	ser = None
	print("nothing connected to com3")

pygame.init()
screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("Tank game")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 36)
big_font = pygame.font.SysFont(None, 72)

tank_x = width // 2
tank_y = height - 40
angle = 90.0
prev_btn = 0

targets = []
score = 0
lives = 3
speed = 0.6
spawn_timer = 0
game_over = False

def get_angle(pot):
	if pot < 0:
		pot = 0
	if pot > 1023:
		pot = 1023
	if pot <= center_pot:
		return (pot / center_pot) * 90.0
	return 90.0 + ((pot - center_pot) / (1023.0 - center_pot)) * 90.0

def reset_state():
	global targets, score, lives, speed, spawn_timer, game_over
	targets = []
	score = 0
	lives = 3
	speed = 0.6
	spawn_timer = 0
	game_over = False

running = True
while running:
	screen.fill(black)
	btn = 0

	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			running = False
		elif event.type == pygame.KEYDOWN:
			if event.key == pygame.K_r and game_over:
				reset_state()

	if ser:
		while ser.in_waiting > 0:
			line = ser.readline().decode("utf-8", errors="ignore").strip()
			parts = line.split(",")
			if len(parts) == 2 and parts[0].isdigit() and parts[1] in ("0", "1"):
				pot = int(parts[0])
				btn = int(parts[1])
				print(pot)
				angle = get_angle(pot)

	just_pressed = (btn == 1 and prev_btn == 0)
	prev_btn = btn

	if just_pressed and game_over:
		reset_state()

	if not game_over:
		speed += 0.001
		spawn_timer += 1

		if spawn_timer >= 100:
			x = random.randint(40, width - 40)
			targets.append([x, -20])
			spawn_timer = 0

		remaining_targets = []
		for t in targets:
			t[1] += speed
			pygame.draw.circle(screen, red, (int(t[0]), int(t[1])), 18)

			if t[1] > height:
				lives -= 1
				if ser:
					ser.write(b"L")
				if lives <= 0:
					lives = 0
					game_over = True
			else:
				remaining_targets.append(t)
		targets = remaining_targets

		rad = math.radians(angle)
		barrel_x = tank_x + math.cos(rad) * 55
		barrel_y = tank_y - math.sin(rad) * 55
		pygame.draw.line(screen, light_green, (tank_x, tank_y), (barrel_x, barrel_y), 10)
		pygame.draw.rect(screen, green, (tank_x - 35, tank_y - 10, 70, 30), border_radius=6)

	score_text = font.render(f"Score: {score}", True, white)
	screen.blit(score_text, (15, 15))

	for i in range(lives):
		pygame.draw.circle(screen, red, (width - 30 - i * 32, 28), 11)

	if game_over:
		over_text = big_font.render("GAME OVER", True, red)
		final_text = font.render(f"Final Score: {score}", True, white)
		restart_text = font.render("Press Button to Restart", True, gray)
		screen.blit(over_text, over_text.get_rect(center=(width // 2, height // 2 - 50)))
		screen.blit(final_text, final_text.get_rect(center=(width // 2, height // 2 + 15)))
		screen.blit(restart_text, restart_text.get_rect(center=(width // 2, height // 2 + 55)))

	pygame.display.flip()
	clock.tick(60)

if ser:
	ser.close()
pygame.quit()