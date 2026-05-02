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
        
        dx = self.x2 - self.x1
        dy = self.y2 - self.y1
        t = ((x0 - self.x1) * dx + (y0 - self.y1) * dy) / (dx * dx + dy * dy) if (dx * dx + dy * dy) > 0 else 0
        t = max(0, min(1, t))
        
        closest_x = self.x1 + t * dx
        closest_y = self.y1 + t * dy
        
        dist_x = x0 - closest_x
        dist_y = y0 - closest_y
        distance = math.sqrt(dist_x * dist_x + dist_y * dist_y)
        
        if distance < ball_radius + self.thickness / 2:
            return True, (closest_x, closest_y), (dist_x, dist_y)
        return False, None, None
    
    def draw(self, screen):
        pygame.draw.line(screen, (30, 30, 40),
                        (int(self.x1) + 2, int(self.y1) + 2),
                        (int(self.x2) + 2, int(self.y2) + 2),
                        self.thickness + 2)
        pygame.draw.line(screen, self.color,
                        (int(self.x1), int(self.y1)),
                        (int(self.x2), int(self.y2)),
                        self.thickness)
        pygame.draw.line(screen, (120, 120, 140),
                        (int(self.x1), int(self.y1) - 1),
                        (int(self.x2), int(self.y2) - 1),
                        3)


def create_playfield_walls():
    walls = []
    
    walls.append(Wall(PLAYFIELD_LEFT, PLAYFIELD_TOP,
                      PLAYFIELD_LEFT, SCREEN_HEIGHT - 160,
                      color=(70, 70, 90)))
    
    walls.append(Wall(PLAYFIELD_LEFT, SCREEN_HEIGHT - 160,
                      FLIPPER_LEFT_POS[0] - 10, SCREEN_HEIGHT - 110,
                      color=(70, 70, 90)))
    
    walls.append(Wall(LAUNCH_CHANNEL_LEFT, PLAYFIELD_TOP,
                      LAUNCH_CHANNEL_LEFT, 200,
                      color=(70, 70, 90)))
    
    walls.append(Wall(PLAYFIELD_RIGHT, 200,
                      PLAYFIELD_RIGHT, SCREEN_HEIGHT - 180,
                      color=(70, 70, 90)))
    
    walls.append(Wall(PLAYFIELD_RIGHT, SCREEN_HEIGHT - 180,
                      FLIPPER_RIGHT_POS[0] + FLIPPER_WIDTH + 10, SCREEN_HEIGHT - 110,
                      color=(70, 70, 90)))
    
    walls.append(Wall(LAUNCH_CHANNEL_LEFT, 200,
                      PLAYFIELD_RIGHT, 200,
                      color=(70, 70, 90)))
    
    walls.append(Wall(PLAYFIELD_LEFT, PLAYFIELD_TOP,
                      SCREEN_WIDTH // 2 - 80, PLAYFIELD_TOP,
                      color=(70, 70, 90)))
    
    walls.append(Wall(SCREEN_WIDTH // 2 - 80, PLAYFIELD_TOP,
                      SCREEN_WIDTH // 2 + 50, PLAYFIELD_TOP + 40,
                      color=(70, 70, 90)))
    
    walls.append(Wall(SCREEN_WIDTH // 2 + 50, PLAYFIELD_TOP + 40,
                      LAUNCH_CHANNEL_LEFT, 130,
                      color=(70, 70, 90)))
    
    walls.append(Wall(LAUNCH_CHANNEL_LEFT, 130,
                      LAUNCH_CHANNEL_LEFT, PLAYFIELD_TOP,
                      color=(70, 70, 90)))
    
    walls.append(Wall(LAUNCH_CHANNEL_RIGHT, PLAYFIELD_TOP,
                      LAUNCH_CHANNEL_RIGHT, SCREEN_HEIGHT - 50,
                      color=(70, 70, 90)))
    
    walls.append(Wall(PLAYFIELD_LEFT + 60, 150,
                      PLAYFIELD_LEFT + 160, 200,
                      color=(60, 60, 80), thickness=10))
    
    walls.append(Wall(PLAYFIELD_RIGHT - 60, 300,
                      PLAYFIELD_RIGHT - 160, 350,
                      color=(60, 60, 80), thickness=10))
    
    walls.append(Wall(PLAYFIELD_LEFT + 100, 400,
                      PLAYFIELD_LEFT + 200, 450,
                      color=(60, 60, 80), thickness=10))
    
    walls.append(Wall(FLIPPER_LEFT_POS[0] + FLIPPER_WIDTH, FLIPPER_LEFT_POS[1] - 30,
                      FLIPPER_LEFT_POS[0] + FLIPPER_WIDTH + 40, FLIPPER_LEFT_POS[1] + 30,
                      color=(60, 60, 80), thickness=8))
    
    walls.append(Wall(FLIPPER_RIGHT_POS[0], FLIPPER_RIGHT_POS[1] - 30,
                      FLIPPER_RIGHT_POS[0] - 40, FLIPPER_RIGHT_POS[1] + 30,
                      color=(60, 60, 80), thickness=8))
    
    return walls
