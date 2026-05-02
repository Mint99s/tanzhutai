import pygame
import math
from config import *

class Flipper:
    def __init__(self, position, is_left):
        self.position = position
        self.is_left = is_left
        
        if is_left:
            self.angle = FLIPPER_REST_ANGLE
            self.rest_angle = FLIPPER_REST_ANGLE
            self.max_angle = FLIPPER_MAX_ANGLE
        else:
            self.angle = math.pi - FLIPPER_REST_ANGLE
            self.rest_angle = math.pi - FLIPPER_REST_ANGLE
            self.max_angle = math.pi - FLIPPER_MAX_ANGLE
        
        self.is_active = False
        self.target_angle = self.angle
    
    def update(self, key_pressed):
        if self.is_left:
            if key_pressed:
                self.target_angle = self.max_angle
            else:
                self.target_angle = self.rest_angle
        else:
            if key_pressed:
                self.target_angle = self.max_angle
            else:
                self.target_angle = self.rest_angle
        
        angle_diff = self.target_angle - self.angle
        if abs(angle_diff) > 0.001:
            self.angle += angle_diff * FLIPPER_ROTATION_SPEED * 3
        else:
            self.angle = self.target_angle
        
        self.is_active = key_pressed
    
    def get_line_points(self):
        x, y = self.position
        
        start_x = x
        start_y = y
        
        if self.is_left:
            end_x = x + FLIPPER_WIDTH * math.cos(self.angle)
            end_y = y - FLIPPER_WIDTH * math.sin(self.angle)
        else:
            end_x = x - FLIPPER_WIDTH * math.cos(math.pi - self.angle)
            end_y = y - FLIPPER_WIDTH * math.sin(math.pi - self.angle)
        
        return ((start_x, start_y), (end_x, end_y))
    
    def get_rect(self):
        x, y = self.position
        
        if self.is_left:
            rect_x = x - 10
            rect_y = y - FLIPPER_WIDTH - 10
            rect_width = FLIPPER_WIDTH + 20
            rect_height = FLIPPER_WIDTH + 20
        else:
            rect_x = x - FLIPPER_WIDTH - 10
            rect_y = y - FLIPPER_WIDTH - 10
            rect_width = FLIPPER_WIDTH + 20
            rect_height = FLIPPER_WIDTH + 20
        
        return pygame.Rect(rect_x, rect_y, rect_width, rect_height)
    
    def draw(self, screen):
        x, y = self.position
        
        (start_x, start_y), (end_x, end_y) = self.get_line_points()
        
        pygame.draw.circle(screen, (40, 40, 40), (int(start_x) + 2, int(start_y) + 2), 18)
        pygame.draw.circle(screen, DARK_GRAY, (int(start_x), int(start_y)), 16)
        pygame.draw.circle(screen, GRAY, (int(start_x), int(start_y)), 12)
        pygame.draw.circle(screen, LIGHT_GRAY, (int(start_x) - 3, int(start_y) - 3), 5)
        
        pygame.draw.line(screen, (50, 50, 50),
                        (int(start_x) + 2, int(start_y) + 2),
                        (int(end_x) + 2, int(end_y) + 2),
                        FLIPPER_HEIGHT + 6)
        
        pygame.draw.line(screen, (60, 60, 60),
                        (int(start_x), int(start_y)),
                        (int(end_x), int(end_y)),
                        FLIPPER_HEIGHT + 2)
        
        pygame.draw.line(screen, FLIPPER_COLOR,
                        (int(start_x), int(start_y)),
                        (int(end_x), int(end_y)),
                        FLIPPER_HEIGHT)
        
        pygame.draw.line(screen, (255, 220, 150),
                        (int(start_x), int(start_y) - 3),
                        (int(end_x), int(end_y) - 3),
                        4)
        
        tip_x = end_x
        tip_y = end_y
        pygame.draw.circle(screen, FLIPPER_COLOR, (int(tip_x), int(tip_y)), FLIPPER_HEIGHT // 2)
        pygame.draw.circle(screen, (255, 220, 150), (int(tip_x) - 1, int(tip_y) - 2), FLIPPER_HEIGHT // 4)
        
        if self.is_active:
            glow_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            pygame.draw.line(glow_surface, (255, 165, 0, 80),
                           (int(start_x), int(start_y)),
                           (int(end_x), int(end_y)),
                           FLIPPER_HEIGHT + 15)
            screen.blit(glow_surface, (0, 0))
