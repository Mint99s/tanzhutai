import pygame
import math
from config import *

class RewardLight:
    def __init__(self, position, radius, color):
        self.position = position
        self.radius = radius
        self.color = color
        self.is_lit = False
        self.lit_timer = 0
        self.pulse_phase = 0
        self.blink_speed = 0.1
    
    def trigger(self):
        self.is_lit = True
        self.lit_timer = 120  # 2秒
    
    def update(self):
        if self.lit_timer > 0:
            self.lit_timer -= 1
            self.pulse_phase += self.blink_speed
        else:
            self.is_lit = False
            self.pulse_phase = 0
    
    def draw(self, screen):
        x, y = self.position
        
        # 绘制灯座（金属质感）
        # 外圈阴影
        pygame.draw.circle(screen, (30, 30, 30), 
                          (int(x) + 2, int(y) + 2), 
                          self.radius + 5)
        
        # 灯座主体
        pygame.draw.circle(screen, (60, 60, 60), 
                          (int(x), int(y)), 
                          self.radius + 3)
        
        # 灯座内圈
        pygame.draw.circle(screen, (80, 80, 80), 
                          (int(x), int(y)), 
                          self.radius + 1)
        
        # 绘制灯泡
        if self.is_lit:
            # 发光效果
            pulse_intensity = abs(math.sin(self.pulse_phase))
            
            # 外发光
            glow_radius = int(self.radius + 10 + pulse_intensity * 10)
            glow_color = tuple(min(255, int(c * (1 + pulse_intensity * 0.5))) 
                             for c in self.color[:3])
            pygame.draw.circle(screen, (*glow_color, 100), 
                              (int(x), int(y)), 
                              glow_radius)
            
            # 灯泡主体（高亮）
            pygame.draw.circle(screen, self.color, 
                              (int(x), int(y)), 
                              self.radius)
            
            # 高光
            highlight_radius = int(self.radius * 0.4)
            highlight_color = (255, 255, 255)
            pygame.draw.circle(screen, highlight_color, 
                              (int(x) - 3, int(y) - 3), 
                              highlight_radius)
        else:
            # 未点亮状态（较暗）
            dim_color = tuple(int(c * 0.3) for c in self.color[:3])
            pygame.draw.circle(screen, dim_color, 
                              (int(x), int(y)), 
                              self.radius)
            
            # 微弱高光
            highlight_radius = int(self.radius * 0.3)
            pygame.draw.circle(screen, (100, 100, 100), 
                              (int(x) - 2, int(y) - 2), 
                              highlight_radius)
