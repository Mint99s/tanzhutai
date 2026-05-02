import pygame
from config import *

class ScoreZone:
    def __init__(self, position, radius, color, points):
        self.position = position
        self.radius = radius
        self.color = color
        self.points = points
        self.is_active = False
        self.animation_timer = 0
        self.pulse_size = 0
        self.lit = False
    
    def trigger(self):
        self.is_active = True
        self.animation_timer = 60
        self.lit = not self.lit
    
    def reset(self):
        self.is_active = False
        self.animation_timer = 0
        self.pulse_size = 0
        self.lit = False
    
    def update(self):
        if self.animation_timer > 0:
            self.animation_timer -= 1
            # 脉冲动画
            self.pulse_size = abs(math.sin(self.animation_timer * 0.3)) * 10
        else:
            self.pulse_size = 0
            self.is_active = False
    
    def draw(self, screen):
        x, y = self.position
        
        # 绘制发光环（如果被激活）
        if self.pulse_size > 0:
            pygame.draw.circle(screen, (*self.color[:3], 100), 
                              (int(x), int(y)), 
                              int(self.radius + self.pulse_size), 5)
        
        # 绘制外圈（金属质感）
        pygame.draw.circle(screen, (50, 50, 50), 
                          (int(x) + 2, int(y) + 2), 
                          self.radius + 3)
        
        # 外圈
        pygame.draw.circle(screen, (80, 80, 80), 
                          (int(x), int(y)), 
                          self.radius + 2)
        
        # 内圈（彩色）
        if self.lit or self.is_active:
            # 高亮状态
            pygame.draw.circle(screen, (*self.color[:3], 255), 
                              (int(x), int(y)), 
                              self.radius)
            # 高光
            pygame.draw.circle(screen, (255, 255, 255), 
                              (int(x) - 5, int(y) - 5), 
                              self.radius // 3)
        else:
            # 正常状态（较暗）
            dim_color = tuple(int(c * 0.5) for c in self.color[:3])
            pygame.draw.circle(screen, dim_color, 
                              (int(x), int(y)), 
                              self.radius)
        
        # 绘制分数文字
        font = pygame.font.Font(None, 20)
        text = font.render(str(self.points), True, WHITE)
        text_rect = text.get_rect(center=(int(x), int(y)))
        screen.blit(text, text_rect)

import math
