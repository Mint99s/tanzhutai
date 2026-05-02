import pygame
import math
from config import *

class Flipper:
    def __init__(self, position, is_left):
        self.position = position
        self.is_left = is_left
        self.angle = FLIPPER_REST_ANGLE if is_left else -FLIPPER_REST_ANGLE
        self.is_active = False
        self.target_angle = self.angle
    
    def update(self, key_pressed):
        if self.is_left:
            # 左挡板
            if key_pressed:
                self.target_angle = FLIPPER_MAX_ANGLE
            else:
                self.target_angle = FLIPPER_REST_ANGLE
        else:
            # 右挡板
            if key_pressed:
                self.target_angle = -FLIPPER_MAX_ANGLE
            else:
                self.target_angle = -FLIPPER_REST_ANGLE
        
        # 平滑过渡到目标角度
        angle_diff = self.target_angle - self.angle
        if abs(angle_diff) > 0.01:
            self.angle += angle_diff * FLIPPER_ROTATION_SPEED * 2
        else:
            self.angle = self.target_angle
        
        self.is_active = key_pressed
    
    def get_rect(self):
        # 简化碰撞检测，使用矩形
        x, y = self.position
        
        if self.is_left:
            # 左挡板从左下到右上
            rect_x = x
            rect_y = y - FLIPPER_HEIGHT
            rect_width = FLIPPER_WIDTH
            rect_height = FLIPPER_HEIGHT
        else:
            # 右挡板从右下到左上
            rect_x = x - FLIPPER_WIDTH
            rect_y = y - FLIPPER_HEIGHT
            rect_width = FLIPPER_WIDTH
            rect_height = FLIPPER_HEIGHT
        
        return pygame.Rect(rect_x, rect_y, rect_width, rect_height)
    
    def draw(self, screen):
        x, y = self.position
        
        # 计算挡板的端点
        if self.is_left:
            # 左挡板
            start_x = x
            start_y = y
            end_x = x + FLIPPER_WIDTH * math.cos(self.angle)
            end_y = y - FLIPPER_WIDTH * math.sin(self.angle)
        else:
            # 右挡板
            start_x = x
            start_y = y
            end_x = x + FLIPPER_WIDTH * math.cos(self.angle)
            end_y = y - FLIPPER_WIDTH * math.sin(self.angle)
        
        # 绘制挡板底座（金属质感）
        pygame.draw.circle(screen, DARK_GRAY, (int(start_x), int(start_y)), 15)
        pygame.draw.circle(screen, GRAY, (int(start_x), int(start_y)), 10)
        pygame.draw.circle(screen, LIGHT_GRAY, (int(start_x) - 3, int(start_y) - 3), 4)
        
        # 绘制挡板主体（带光泽的金属条）
        # 外阴影
        pygame.draw.line(screen, (80, 80, 80), 
                        (int(start_x) + 2, int(start_y) + 2),
                        (int(end_x) + 2, int(end_y) + 2), 
                        FLIPPER_HEIGHT + 4)
        # 主体
        pygame.draw.line(screen, FLIPPER_COLOR, 
                        (int(start_x), int(start_y)),
                        (int(end_x), int(end_y)), 
                        FLIPPER_HEIGHT)
        # 高光
        pygame.draw.line(screen, (255, 200, 100), 
                        (int(start_x), int(start_y) - 2),
                        (int(end_x), int(end_y) - 2), 
                        4)
        
        # 挡板激活时的发光效果
        if self.is_active:
            # 绘制发光光晕
            glow_surface = pygame.Surface((FLIPPER_WIDTH + 40, FLIPPER_HEIGHT + 40), pygame.SRCALPHA)
            pygame.draw.line(glow_surface, (255, 165, 0, 100), 
                           (20, 20 + FLIPPER_HEIGHT//2),
                           (20 + FLIPPER_WIDTH, 20), 
                           FLIPPER_HEIGHT + 10)
            # 旋转后绘制（简化处理，直接在原位置绘制）
            screen.blit(glow_surface, (int(start_x) - 20, int(start_y) - FLIPPER_HEIGHT//2 - 20))
