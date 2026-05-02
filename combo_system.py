import pygame
import time
from config import *

class ComboSystem:
    def __init__(self):
        self.combo_count = 0
        self.last_hit_time = 0
        self.is_active = False
        self.display_timer = 0
    
    def increment(self):
        current_time = pygame.time.get_ticks()
        
        # 检查是否在连击时间窗口内
        if (current_time - self.last_hit_time) < COMBO_TIMEOUT or self.combo_count == 0:
            self.combo_count += 1
            self.last_hit_time = current_time
            self.is_active = True
            self.display_timer = 60  # 显示1秒
        else:
            # 超时，重置连击
            self.reset()
            self.combo_count = 1
            self.last_hit_time = current_time
            self.is_active = True
            self.display_timer = 60
    
    def update(self):
        current_time = pygame.time.get_ticks()
        
        # 检查连击是否超时
        if self.is_active and (current_time - self.last_hit_time) > COMBO_TIMEOUT:
            self.reset()
        
        # 更新显示计时器
        if self.display_timer > 0:
            self.display_timer -= 1
    
    def reset(self):
        self.combo_count = 0
        self.last_hit_time = 0
        self.is_active = False
        self.display_timer = 0
    
    def get_multiplier(self):
        if self.combo_count == 0:
            return 1.0
        
        # 返回对应的倍率，如果超出范围则使用最大倍率
        index = min(self.combo_count - 1, len(COMBO_MULTIPLIERS) - 1)
        return COMBO_MULTIPLIERS[index]
    
    def should_display(self):
        return self.combo_count > 1 and self.display_timer > 0
