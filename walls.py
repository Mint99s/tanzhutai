import pygame
import math
from config import *

class Wall:
    def __init__(self, x1, y1, x2, y2, color=WALL_COLOR, thickness=WALL_THICKNESS, is_bouncy=True):
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2
        self.color = color
        self.thickness = thickness
        self.is_bouncy = is_bouncy
        
        # 计算法向量
        dx = self.x2 - self.x1
        dy = self.y2 - self.y1
        length = math.sqrt(dx * dx + dy * dy)
        if length > 0:
            self.nx = -dy / length
            self.ny = dx / length
        else:
            self.nx = 0
            self.ny = 1
    
    def get_normal(self):
        return (self.nx, self.ny)
    
    def check_collision(self, ball_pos, ball_radius):
        x0, y0 = ball_pos
        
        # 计算线段上最近的点
        dx = self.x2 - self.x1
        dy = self.y2 - self.y1
        t = ((x0 - self.x1) * dx + (y0 - self.y1) * dy) / (dx * dx + dy * dy) if (dx * dx + dy * dy) > 0 else 0
        t = max(0, min(1, t))
        
        closest_x = self.x1 + t * dx
        closest_y = self.y1 + t * dy
        
        # 计算距离
        dist_x = x0 - closest_x
        dist_y = y0 - closest_y
        distance = math.sqrt(dist_x * dist_x + dist_y * dist_y)
        
        if distance < ball_radius + self.thickness / 2:
            return True, (closest_x, closest_y), (dist_x, dist_y)
        return False, None, None
    
    def draw(self, screen):
        # 绘制墙壁（金属质感）
        # 阴影
        pygame.draw.line(screen, (30, 30, 40),
                        (int(self.x1) + 2, int(self.y1) + 2),
                        (int(self.x2) + 2, int(self.y2) + 2),
                        self.thickness + 2)
        # 主体
        pygame.draw.line(screen, self.color,
                        (int(self.x1), int(self.y1)),
                        (int(self.x2), int(self.y2)),
                        self.thickness)
        # 高光
        pygame.draw.line(screen, (120, 120, 140),
                        (int(self.x1), int(self.y1) - 2),
                        (int(self.x2), int(self.y2) - 2),
                        3)


def create_playfield_walls():
    walls = []
    
    # 左边界墙 - 从顶部到底部挡板区域
    walls.append(Wall(PLAYFIELD_LEFT, PLAYFIELD_TOP, 
                      PLAYFIELD_LEFT, SCREEN_HEIGHT - 150))
    
    # 右边界墙（游戏区域，不是发射器通道）
    walls.append(Wall(PLAYFIELD_RIGHT, PLAYFIELD_TOP,
                      PLAYFIELD_RIGHT, 200))
    
    # 顶部边界墙 - 左半部分
    walls.append(Wall(PLAYFIELD_LEFT, PLAYFIELD_TOP,
                      SCREEN_WIDTH // 2 - 100, PLAYFIELD_TOP))
    
    # 顶部边界墙 - 右半部分（弯曲引导）
    # 使用折线来模拟弯曲
    walls.append(Wall(SCREEN_WIDTH // 2 - 100, PLAYFIELD_TOP,
                      SCREEN_WIDTH // 2 + 50, PLAYFIELD_TOP + 30))
    walls.append(Wall(SCREEN_WIDTH // 2 + 50, PLAYFIELD_TOP + 30,
                      PLAYFIELD_RIGHT, 120))
    
    # 发射器通道左墙
    walls.append(Wall(LAUNCH_CHANNEL_LEFT, PLAYFIELD_TOP,
                      LAUNCH_CHANNEL_LEFT, SCREEN_HEIGHT - 50))
    
    # 发射器通道右墙
    walls.append(Wall(LAUNCH_CHANNEL_RIGHT, PLAYFIELD_TOP,
                      LAUNCH_CHANNEL_RIGHT, SCREEN_HEIGHT - 50))
    
    # 底部左引导墙（引导球到左挡板）
    walls.append(Wall(PLAYFIELD_LEFT, SCREEN_HEIGHT - 150,
                      FLIPPER_LEFT_POS[0] - 20, SCREEN_HEIGHT - 100))
    
    # 底部右引导墙（引导球到右挡板）
    walls.append(Wall(PLAYFIELD_RIGHT, 200,
                      SCREEN_WIDTH - 260, SCREEN_HEIGHT - 130))
    
    # 中间分隔墙（防止球直接从中间掉落）
    # 左挡板右侧引导
    walls.append(Wall(FLIPPER_LEFT_POS[0] + FLIPPER_WIDTH - 10, SCREEN_HEIGHT - 100,
                      SCREEN_WIDTH // 2, SCREEN_HEIGHT - 60, 
                      thickness=8))
    
    # 右挡板左侧引导
    walls.append(Wall(FLIPPER_RIGHT_POS[0], SCREEN_HEIGHT - 100,
                      SCREEN_WIDTH // 2, SCREEN_HEIGHT - 60,
                      thickness=8))
    
    # 装饰性墙壁/障碍
    # 左侧斜坡
    walls.append(Wall(PLAYFIELD_LEFT + 50, 150,
                      PLAYFIELD_LEFT + 150, 200,
                      color=(70, 70, 90), thickness=10))
    
    # 右侧斜坡
    walls.append(Wall(PLAYFIELD_RIGHT - 50, 150,
                      PLAYFIELD_RIGHT - 150, 200,
                      color=(70, 70, 90), thickness=10))
    
    return walls
