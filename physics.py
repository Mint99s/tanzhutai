import pygame
from config import *

class Ball:
    def __init__(self):
        self.reset()
    
    def reset(self, position=None, velocity=None):
        if position is None:
            self.position = (LAUNCHER_POS[0] + LAUNCHER_WIDTH // 2, LAUNCHER_POS[1] - BALL_RADIUS)
        else:
            self.position = position
        
        if velocity is None:
            self.velocity = (0, 0)
        else:
            self.velocity = velocity
        
        self.trail = []
    
    def update(self):
        # 保存位置用于轨迹
        self.trail.append(self.position)
        if len(self.trail) > 20:
            self.trail.pop(0)
        
        # 应用重力
        self.velocity = (
            self.velocity[0],
            self.velocity[1] + GRAVITY
        )
        
        # 应用摩擦力
        self.velocity = (
            self.velocity[0] * FRICTION,
            self.velocity[1] * FRICTION
        )
        
        # 限制最大速度
        speed = (self.velocity[0]**2 + self.velocity[1]**2)**0.5
        if speed > MAX_SPEED:
            scale = MAX_SPEED / speed
            self.velocity = (
                self.velocity[0] * scale,
                self.velocity[1] * scale
            )
        
        # 更新位置
        self.position = (
            self.position[0] + self.velocity[0],
            self.position[1] + self.velocity[1]
        )
    
    def draw(self, screen):
        # 绘制轨迹
        for i, pos in enumerate(self.trail):
            alpha = int(255 * (i / len(self.trail)))
            pygame.draw.circle(screen, (alpha, alpha, alpha), (int(pos[0]), int(pos[1])), 2)
        
        # 绘制弹珠主体（金属质感）
        # 外阴影
        pygame.draw.circle(screen, (100, 100, 100), (int(self.position[0] + 2), int(self.position[1] + 2)), BALL_RADIUS)
        # 主体
        pygame.draw.circle(screen, BALL_COLOR, (int(self.position[0]), int(self.position[1])), BALL_RADIUS)
        # 高光
        pygame.draw.circle(screen, WHITE, (int(self.position[0] - 3), int(self.position[1] - 3)), BALL_RADIUS // 3)
        # 内部反光
        pygame.draw.circle(screen, (150, 150, 150), (int(self.position[0] + 2), int(self.position[1] + 2)), BALL_RADIUS // 4)
