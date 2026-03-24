import pygame
import sys
import math

pygame.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 30)

# 색상
GRAY = (150, 150, 150)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
WHITE = (255, 255, 255)

# 플레이어
player_size = 60
player_pos = [100, 100]

# 중앙 오브젝트
fixed_size = 100
fixed_center = (WIDTH // 2, HEIGHT // 2)

angle1 = 0
angle2 = 0

# ------------------ OBB 함수 ------------------
def get_obb_points(center, size, angle):
    half = size / 2
    local = [(-half,-half),(half,-half),(half,half),(-half,half)]
    rad = math.radians(angle)

    points = []
    for x,y in local:
        rx = x*math.cos(rad) - y*math.sin(rad)
        ry = x*math.sin(rad) + y*math.cos(rad)
        points.append((center[0]+rx, center[1]+ry))
    return points

def get_axes(points):
    axes = []
    for i in range(4):
        p1 = points[i]
        p2 = points[(i+1)%4]
        edge = (p2[0]-p1[0], p2[1]-p1[1])
        normal = (-edge[1], edge[0])

        length = math.hypot(normal[0], normal[1])
        axes.append((normal[0]/length, normal[1]/length))
    return axes[:2]

def project(points, axis):
    dots = [p[0]*axis[0] + p[1]*axis[1] for p in points]
    return min(dots), max(dots)

def sat_collision(p1, p2):
    axes = get_axes(p1) + get_axes(p2)
    for axis in axes:
        min1, max1 = project(p1, axis)
        min2, max2 = project(p2, axis)
        if max1 < min2 or max2 < min1:
            return False
    return True

# ------------------ 루프 ------------------
running = True
while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    keys = pygame.key.get_pressed()

    # 이동
    if keys[pygame.K_LEFT]:
        player_pos[0] -= 5
    if keys[pygame.K_RIGHT]:
        player_pos[0] += 5
    if keys[pygame.K_UP]:
        player_pos[1] -= 5
    if keys[pygame.K_DOWN]:
        player_pos[1] += 5

    angle1 += 2
    angle2 += 1

    # ---------- 중심 ----------
    player_center = (player_pos[0] + player_size/2, player_pos[1] + player_size/2)

    # ---------- AABB ----------
    rect1 = pygame.Rect(player_pos[0], player_pos[1], player_size, player_size)
    rect2 = pygame.Rect(
        fixed_center[0] - fixed_size/2,
        fixed_center[1] - fixed_size/2,
        fixed_size,
        fixed_size
    )
    aabb_hit = rect1.colliderect(rect2)

    # ---------- Circle ----------
    r1 = player_size / 2
    r2 = fixed_size / 2

    dx = player_center[0] - fixed_center[0]
    dy = player_center[1] - fixed_center[1]

    circle_hit = (dx*dx + dy*dy) < (r1 + r2)**2

    # ---------- OBB ----------
    obb1 = get_obb_points(player_center, player_size, angle1)
    obb2 = get_obb_points(fixed_center, fixed_size, angle2)
    obb_hit = sat_collision(obb1, obb2)

    # 배경
    screen.fill(WHITE)

    # ---------- 그리기 ----------
    # AABB
    pygame.draw.rect(screen, RED, rect1, 2)
    pygame.draw.rect(screen, RED, rect2, 2)

    # Circle
    pygame.draw.circle(screen, BLUE, (int(player_center[0]), int(player_center[1])), int(r1), 2)
    pygame.draw.circle(screen, BLUE, (int(fixed_center[0]), int(fixed_center[1])), int(r2), 2)

    # OBB
    pygame.draw.polygon(screen, GREEN, obb1, 2)
    pygame.draw.polygon(screen, GREEN, obb2, 2)

    # ---------- 텍스트 ----------
    circle_text = "Circle: HIT" if circle_hit else "Circle: MISS"
    aabb_text = "AABB: HIT" if aabb_hit else "AABB: MISS"
    obb_text = "OBB: HIT" if obb_hit else "OBB: MISS"

    screen.blit(font.render(circle_text, True, BLUE), (10, 10))
    screen.blit(font.render(aabb_text, True, RED), (10, 40))
    screen.blit(font.render(obb_text, True, GREEN), (10, 70))

    pygame.display.flip()

pygame.quit()
sys.exit()