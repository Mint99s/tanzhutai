import pygame
import math
from config import *

class RotatingObstacle:
    def __init__(self, position, size):
        self.position = position
        self.size = size
        self.rotation = 0
        self.rotation_speed = ROTATION_SPEED
        self.hit_effect = 0
    
    def update(self):
        self.rotation += self.rotation_speed
        if self.hit_effect > 0:
            self.hit_effect -= 0.05
    
    def get_rect(self):
        # 简化碰撞检测，使用旋转矩形的外接圆
        x, y = self.position
        radius = self.size // 2
        return pygame.Rect(x - radius, y - radius, radius * 2, radius * 2)
    
    def draw(self, screen):
        x, y = self.position
        half_size = self.size // 2
        
        # 创建临时表面用于旋转
        surf = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        
        # 绘制旋转障碍（星形或多边形）
        # 计算六个顶点（六边形）
        num_points = 6
        points = []
        for i in range(num_points):
            angle = self.rotation + (i * 2 * math.pi / num_points)
            px = half_size + int(math.cos(angle) * (half_size - 5))
            py = half_size + int(math.sin(angle) * (half_size - 5))
            points.append((px, py))
        
        # 绘制发光效果（如果被击中）
        if self.hit_effect > 0:
            glow_size = int(self.size * (1 + self.hit_effect * 0.3))
            glow_surf = pygame.Surface((glow_size, glow_size), pygame.SRCALPHA)
            pygame.draw.polygon(glow_surf, (255, 255, 255, int(self.hit_effect * 100)),
                               [(glow_size//2 + int(math.cos(self.rotation + i * 2 * math.pi/num_points) * glow_size//2),
                                 glow_size//2 + int(math.sin(self.rotation + i * 2 * math.pi/num_points) * glow_size//2)) 
                                for i in range(num_points)])
            screen.blit(glow_surf, (int(x - glow_size//2), int(y - glow_size//2)))
        
        # 绘制阴影
        shadow_surf = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        shadow_points = [(px + 3, py + 3) for px, py in points]
        pygame.draw.polygon(shadow_surf, (0, 0, 0, 100), shadow_points)
        screen.blit(shadow_surf, (int(x - half_size), int(y - half_size)))
        
        # 绘制主体（金属质感）
        pygame.draw.polygon(surf, ROTATING_OBSTACLE_COLOR, points)
        
        # 绘制高光
        highlight_points = []
        for i in range(num_points):
            angle = self.rotation + (i * 2 * math.pi / num_points)
            px = half_size + int(math.cos(angle) * (half_size - 10))
            py = half_size + int(math.sin(angle) * (half_size - 10)) - 2
            highlight_points.append((px, py))
        pygame.draw.polygon(surf, (200, 100, 255), highlight_points)
        
        # 绘制中心圆
        pygame.draw.circle(surf, DARK_GRAY, (half_size, half_size), 15)
        pygame.draw.circle(surf, GRAY, (half_size, half_size), 10)
        pygame.draw.circle(surf, LIGHT_GRAY, (half_size - 2, half_size - 2), 4)
        
        # 旋转并绘制
        rotated_surf = pygame.transform.rotate(surf, 0)  # 我们手动计算旋转点，不需要额外旋转
        screen.blit(surf, (int(x - half_size), int(y - half_size)))
    
    def trigger_hit(self):
        self.hit_effect = 1.0
