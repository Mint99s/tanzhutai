import pygame
import math
from config import *

class Table:
    def __init__(self, screen):
        self.screen = screen
        self.width = SCREEN_WIDTH
        self.height = SCREEN_HEIGHT
        
        # 预渲染背景
        self.background = self.create_background()
    
    def create_background(self):
        # 创建背景表面
        surf = pygame.Surface((self.width, self.height))
        
        # 填充深色背景
        surf.fill((10, 10, 20))
        
        # 绘制渐变效果
        for y in range(self.height):
            # 垂直线性渐变
            ratio = y / self.height
            r = int(10 + ratio * 20)
            g = int(10 + ratio * 20)
            b = int(20 + ratio * 40)
            pygame.draw.line(surf, (r, g, b), (0, y), (self.width, y))
        
        # 绘制装饰性图案
        self.draw_decorative_patterns(surf)
        
        # 绘制边框（金属质感）
        self.draw_border(surf)
        
        # 绘制挡板区域
        self.draw_flipper_area(surf)
        
        return surf
    
    def draw_decorative_patterns(self, surf):
        # 绘制网格线
        grid_color = (30, 30, 50)
        for x in range(0, self.width, 50):
            pygame.draw.line(surf, grid_color, (x, 0), (x, self.height), 1)
        for y in range(0, self.height, 50):
            pygame.draw.line(surf, grid_color, (0, y), (self.width, y), 1)
        
        # 绘制装饰性圆圈
        decor_colors = [
            (50, 50, 80),
            (60, 60, 100),
            (40, 40, 70)
        ]
        
        # 顶部装饰
        for i in range(5):
            x = 100 + i * 150
            y = 60
            color = decor_colors[i % len(decor_colors)]
            pygame.draw.circle(surf, color, (x, y), 20, 2)
            pygame.draw.circle(surf, (20, 20, 40), (x, y), 10)
        
        # 侧边装饰
        for y in range(150, self.height - 200, 100):
            # 左侧
            pygame.draw.rect(surf, (40, 40, 60), (30, y, 15, 60))
            pygame.draw.rect(surf, (30, 30, 50), (30, y, 15, 60), 2)
            
            # 右侧
            pygame.draw.rect(surf, (40, 40, 60), (self.width - 45, y, 15, 60))
            pygame.draw.rect(surf, (30, 30, 50), (self.width - 45, y, 15, 60), 2)
        
        # 绘制角落装饰
        corner_positions = [
            (60, 120),
            (self.width - 60, 120),
            (60, 300),
            (self.width - 60, 300)
        ]
        
        for x, y in corner_positions:
            # 六边形装饰
            self.draw_hexagon(surf, x, y, 25, (50, 50, 80), 2)
            self.draw_hexagon(surf, x, y, 15, (30, 30, 50), 0)
    
    def draw_hexagon(self, surf, x, y, size, color, width=0):
        points = []
        for i in range(6):
            angle = i * math.pi / 3
            px = x + int(math.cos(angle) * size)
            py = y + int(math.sin(angle) * size)
            points.append((px, py))
        
        if width == 0:
            pygame.draw.polygon(surf, color, points)
        else:
            pygame.draw.polygon(surf, color, points, width)
    
    def draw_border(self, surf):
        # 外边框（深金属色）
        pygame.draw.rect(surf, (40, 40, 40), (0, 0, self.width, self.height), 10)
        
        # 内边框（亮金属色）
        pygame.draw.rect(surf, (80, 80, 80), (5, 5, self.width - 10, self.height - 10), 3)
        
        # 角落螺丝装饰
        screw_positions = [
            (20, 20),
            (self.width - 20, 20),
            (20, self.height - 20),
            (self.width - 20, self.height - 20)
        ]
        
        for x, y in screw_positions:
            # 螺丝底座
            pygame.draw.circle(surf, (50, 50, 50), (x, y), 12)
            pygame.draw.circle(surf, (70, 70, 70), (x, y), 8)
            pygame.draw.circle(surf, (60, 60, 60), (x, y), 5)
            
            # 十字槽
            pygame.draw.line(surf, (40, 40, 40), (x - 4, y), (x + 4, y), 2)
            pygame.draw.line(surf, (40, 40, 40), (x, y - 4), (x, y + 4), 2)
    
    def draw_flipper_area(self, surf):
        # 挡板区域背景
        area_rect = (
            FLIPPER_LEFT_POS[0] - 30,
            FLIPPER_LEFT_POS[1] - 50,
            FLIPPER_RIGHT_POS[0] - FLIPPER_LEFT_POS[0] + FLIPPER_WIDTH + 60,
            80
        )
        
        # 绘制深色背景区域
        pygame.draw.rect(surf, (15, 15, 25), area_rect, border_radius=10)
        pygame.draw.rect(surf, (30, 30, 50), area_rect, 3, border_radius=10)
        
        # 绘制发射通道（底部中心）
        channel_x = LAUNCHER_POS[0] - 5
        channel_width = LAUNCHER_WIDTH + 10
        channel_height = 200
        
        # 通道背景
        pygame.draw.rect(surf, (20, 20, 30), 
                        (channel_x, LAUNCHER_POS[1] - channel_height + 50, 
                         channel_width, channel_height))
        
        # 通道边框
        pygame.draw.rect(surf, (50, 50, 70), 
                        (channel_x, LAUNCHER_POS[1] - channel_height + 50, 
                         channel_width, channel_height), 2)
        
        # 通道内的导向线
        for y in range(LAUNCHER_POS[1] - channel_height + 60, LAUNCHER_POS[1], 30):
            pygame.draw.line(surf, (40, 40, 60), 
                           (channel_x + 3, y), (channel_x + 3, y + 15))
            pygame.draw.line(surf, (40, 40, 60), 
                           (channel_x + channel_width - 3, y), (channel_x + channel_width - 3, y + 15))
    
    def draw(self):
        # 绘制预渲染的背景
        self.screen.blit(self.background, (0, 0))
        
        # 绘制动态装饰效果
        self.draw_dynamic_effects()
    
    def draw_dynamic_effects(self):
        # 获取当前时间用于动画
        current_time = pygame.time.get_ticks()
        
        # 顶部装饰性闪烁点
        for i in range(5):
            x = 100 + i * 150
            y = 60
            # 基于时间的闪烁效果
            phase = (current_time + i * 200) / 500
            brightness = int(100 + 50 * math.sin(phase))
            color = (brightness, brightness, brightness + 50)
            
            pygame.draw.circle(self.screen, color, (x, y), 8)
        
        # 侧边装饰性脉冲效果
        for y in range(150, self.height - 200, 100):
            phase = (current_time + y * 10) / 800
            pulse = int(30 + 20 * math.sin(phase))
            
            # 左侧
            pygame.draw.rect(self.screen, (pulse, pulse, pulse + 30), 
                           (32, y + 2, 11, 56))
            
            # 右侧
            pygame.draw.rect(self.screen, (pulse, pulse, pulse + 30), 
                           (self.width - 43, y + 2, 11, 56))
