import pygame
import sys

pygame.init()
WIDTH, HEIGHT = 600, 400
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("벽돌 깨기 게임")
clock = pygame.time.Clock()

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 50, 50) 

paddle = pygame.Rect(WIDTH // 2 - 50, HEIGHT - 30, 100, 15)
paddle_speed = 7

ball = pygame.Rect(WIDTH // 2 - 10, HEIGHT // 2, 20, 20)
ball_speed_x = 5
ball_speed_y = -5

# 벽돌 생성
bricks = []
for row in range(5):
    for col in range(8):
        brick = pygame.Rect(col * 73 + 15, row * 35 + 50, 60, 25)
        bricks.append(brick)

score = 0
font = pygame.font.SysFont(None, 30)
is_game_over = False

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    keys = pygame.key.get_pressed()
    screen.fill(BLACK)

    # 게임 진행 중 
    if len(bricks) > 0 and not is_game_over:
        if keys[pygame.K_LEFT] and paddle.left > 0:
            paddle.move_ip(-paddle_speed, 0)
        if keys[pygame.K_RIGHT] and paddle.right < WIDTH:
            paddle.move_ip(paddle_speed, 0)

        ball.move_ip(ball_speed_x, ball_speed_y)

        if ball.left <= 0 or ball.right >= WIDTH:
            ball_speed_x *= -1
        if ball.top <= 0:
            ball_speed_y *= -1
        
        # 공이 바닥에 떨어지면 게임오버상태로 변경
        if ball.bottom >= HEIGHT:
            is_game_over = True 

        if ball.colliderect(paddle) and ball_speed_y > 0:
            ball_speed_y *= -1

        hit_index = ball.collidelist(bricks)
        if hit_index != -1:
            bricks.pop(hit_index)
            ball_speed_y *= -1
            score += 10

        pygame.draw.rect(screen, WHITE, paddle)
        pygame.draw.ellipse(screen, WHITE, ball)
        for brick in bricks:
            pygame.draw.rect(screen, WHITE, brick)

        score_text = font.render(f"SCORE: {score}", True, WHITE)
        screen.blit(score_text, (10, 10))

    # 게임 오버 
    elif is_game_over:
        gameover_text = font.render("GAME OVER", True, RED)
        restart_text = font.render("Press SPACE to Restart", True, WHITE)
        screen.blit(gameover_text, (WIDTH//2 - 60, HEIGHT//2 - 20))
        screen.blit(restart_text, (WIDTH//2 - 110, HEIGHT//2 + 20))

        # 스페이스바 누르면 모두 초기화 후 재실행
        if keys[pygame.K_SPACE]:
            bricks.clear() 
            for row in range(5):
                for col in range(8):
                    brick = pygame.Rect(col * 73 + 15, row * 35 + 50, 60, 25)
                    bricks.append(brick)
            ball.x, ball.y = WIDTH // 2 - 10, HEIGHT // 2
            ball_speed_y = -5
            paddle.x = WIDTH // 2 - 50
            score = 0
            is_game_over = False 

    # 게임 클리어 
    else:
        clear_text = font.render("CLEAR!", True, WHITE)
        restart_text = font.render("Press SPACE to Restart", True, WHITE)
        screen.blit(clear_text, (WIDTH//2 - 40, HEIGHT//2 - 20))
        screen.blit(restart_text, (WIDTH//2 - 110, HEIGHT//2 + 20))

        if keys[pygame.K_SPACE]:
            bricks.clear()
            for row in range(5):
                for col in range(8):
                    brick = pygame.Rect(col * 73 + 15, row * 35 + 50, 60, 25)
                    bricks.append(brick)
            ball.x, ball.y = WIDTH // 2 - 10, HEIGHT // 2
            ball_speed_y = -5
            paddle.x = WIDTH // 2 - 50
            score = 0
            is_game_over = False

    pygame.display.flip()
    clock.tick(60)