import pygame
from config import *

class Launcher:
    def __init__(self):
        self.position = LAUNCHER_POS
        self.power = 0
        self.is_charging = False
        self.spring_compression = 0
    
    def start_charging(self):
        self.is_charging = True
        self.power = 0
        self.spring_compression = 0
    
    def update(self, key_pressed):
        if self.is_charging and key_pressed:
            if self.power < MAX_LAUNCH_POWER:
                self.power += LAUNCH_POWER_INCREMENT
                self.power = min(self.power, MAX_LAUNCH_POWER)
                self.spring_compression = (self.power / MAX_LAUNCH_POWER) * 30
        elif not key_pressed:
            self.is_charging = False
    
    def release(self):
        power = self.power
        self.power = 0
        self.spring_compression = 0
        return power
    
    def draw(self, screen):
        x, y = self.position
        width = LAUNCHER_WIDTH
        height = LAUNCHER_HEIGHT
        
        pygame.draw.rect(screen, (30, 30, 30), 
                        (x + 3, y + 3, width + 6, height + 6), 
                        border_radius=5)
        pygame.draw.rect(screen, DARK_GRAY, 
                        (x, y, width, height), 
                        border_radius=5)
        pygame.draw.rect(screen, (80, 80, 80), 
                        (x + 3, y + 3, width - 6, height - 6), 
                        border_radius=3)
        pygame.draw.rect(screen, (100, 100, 100), 
                        (x + 3, y + 3, width - 6, 3), 
                        border_radius=3)
        
        spring_x = x + width // 2
        spring_start_y = y + height - 10
        spring_end_y = y + 10 + self.spring_compression
        
        num_coils = 8
        coil_width = width - 10
        for i in range(num_coils):
            progress = i / (num_coils - 1)
            current_y = spring_start_y - (spring_start_y - spring_end_y) * progress
            
            offset = (-1) ** i * (coil_width // 4)
            pygame.draw.circle(screen, (150, 150, 150),
                              (int(spring_x + offset), int(current_y)), 3)
            if i < num_coils - 1:
                next_progress = (i + 1) / (num_coils - 1)
                next_y = spring_start_y - (spring_start_y - spring_end_y) * next_progress
                next_offset = (-1) ** (i + 1) * (coil_width // 4)
                pygame.draw.line(screen, (150, 150, 150),
                               (int(spring_x + offset), int(current_y)),
                               (int(spring_x + next_offset), int(next_y)), 2)
        
        platform_y = y + 10 + self.spring_compression
        pygame.draw.rect(screen, (180, 180, 180),
                        (x + 5, platform_y - 5, width - 10, 10),
                        border_radius=3)
        pygame.draw.rect(screen, (200, 200, 200),
                        (x + 5, platform_y - 5, width - 10, 3),
                        border_radius=3)
        
        if self.power > 0:
            bar_width = 10
            bar_x = x - 20
            bar_height = height - 20
            bar_y = y + 10
            
            pygame.draw.rect(screen, (50, 50, 50),
                            (bar_x, bar_y, bar_width, bar_height),
                            border_radius=3)
            
            fill_ratio = min(self.power / MAX_LAUNCH_POWER, 1.0)
            fill_height = int(bar_height * fill_ratio)
            fill_y = bar_y + bar_height - fill_height
            
            if fill_ratio < 0.5:
                green = int(255 * fill_ratio * 2)
                color = (0, green, 255)
            else:
                red = int(255 * (fill_ratio - 0.5) * 2)
                color = (red, 255, 0)
            
            color = tuple(max(0, min(255, c)) for c in color)
            
            pygame.draw.rect(screen, color,
                            (bar_x, fill_y, bar_width, fill_height),
                            border_radius=3)
            
            pygame.draw.rect(screen, (100, 100, 100),
                            (bar_x, bar_y, bar_width, bar_height), 2,
                            border_radius=3)
        
        screw_positions = [
            (x + 5, y + 5),
            (x + width - 5, y + 5),
            (x + 5, y + height - 5),
            (x + width - 5, y + height - 5)
        ]
        for sx, sy in screw_positions:
            pygame.draw.circle(screen, (60, 60, 60), (int(sx), int(sy)), 4)
            pygame.draw.circle(screen, (80, 80, 80), (int(sx), int(sy)), 2)
