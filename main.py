import pygame
import sys
from config import *
from physics import Ball
from flipper import Flipper
from launcher import Launcher
from obstacle import RotatingObstacle
from score_zone import ScoreZone
from reward_light import RewardLight
from combo_system import ComboSystem
from table import Table

class PinballGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("弹珠台游戏")
        self.clock = pygame.time.Clock()
        
        # 初始化游戏对象
        self.table = Table(self.screen)
        self.ball = Ball()
        self.left_flipper = Flipper(FLIPPER_LEFT_POS, True)
        self.right_flipper = Flipper(FLIPPER_RIGHT_POS, False)
        self.launcher = Launcher()
        self.combo_system = ComboSystem()
        
        # 创建旋转障碍
        self.rotating_obstacles = [
            RotatingObstacle((SCREEN_WIDTH // 2, 200), ROTATING_OBSTACLE_SIZE),
            RotatingObstacle((SCREEN_WIDTH // 4, 350), ROTATING_OBSTACLE_SIZE),
            RotatingObstacle((SCREEN_WIDTH * 3 // 4, 350), ROTATING_OBSTACLE_SIZE)
        ]
        
        # 创建得分区域
        self.score_zones = [
            ScoreZone((SCREEN_WIDTH // 4, 150), SCORE_ZONE_RADIUS, GREEN, 100),
            ScoreZone((SCREEN_WIDTH * 3 // 4, 150), SCORE_ZONE_RADIUS, BLUE, 200),
            ScoreZone((SCREEN_WIDTH // 2, 250), SCORE_ZONE_RADIUS, YELLOW, 300),
            ScoreZone((SCREEN_WIDTH // 3, 400), SCORE_ZONE_RADIUS, RED, 500),
            ScoreZone((SCREEN_WIDTH * 2 // 3, 400), SCORE_ZONE_RADIUS, PURPLE, 400)
        ]
        
        # 创建奖励灯
        self.reward_lights = []
        light_positions = [
            (100, 100), (200, 80), (300, 100),
            (SCREEN_WIDTH - 100, 100), (SCREEN_WIDTH - 200, 80), (SCREEN_WIDTH - 300, 100)
        ]
        for i, pos in enumerate(light_positions):
            self.reward_lights.append(RewardLight(pos, REWARD_LIGHT_RADIUS, REWARD_LIGHT_COLORS[i]))
        
        # 游戏状态
        self.game_state = GAME_STATE_READY
        self.score = 0
        self.balls = INITIAL_BALLS
        self.high_score = 0
        
        # 字体
        self.font = pygame.font.Font(None, FONT_SIZE)
        self.small_font = pygame.font.Font(None, SMALL_FONT_SIZE)
        
        # 按键状态
        self.left_flipper_key = False
        self.right_flipper_key = False
        self.launch_key = False
        
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            # 键盘事件
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    self.left_flipper_key = True
                elif event.key == pygame.K_RIGHT:
                    self.right_flipper_key = True
                elif event.key == pygame.K_SPACE:
                    self.launch_key = True
                    if self.game_state == GAME_STATE_READY:
                        self.launcher.start_charging()
                elif event.key == pygame.K_r and self.game_state == GAME_STATE_OVER:
                    self.reset_game()
            
            if event.type == pygame.KEYUP:
                if event.key == pygame.K_LEFT:
                    self.left_flipper_key = False
                elif event.key == pygame.K_RIGHT:
                    self.right_flipper_key = False
                elif event.key == pygame.K_SPACE:
                    self.launch_key = False
                    if self.game_state == GAME_STATE_READY:
                        power = self.launcher.release()
                        if power > 0:
                            self.launch_ball(power)
    
    def launch_ball(self, power):
        # 计算发射方向（向上）
        dx = 0
        dy = -power * 0.5
        self.ball.reset(
            (LAUNCHER_POS[0] + LAUNCHER_WIDTH // 2, LAUNCHER_POS[1] - BALL_RADIUS),
            (dx, dy)
        )
        self.game_state = GAME_STATE_PLAYING
    
    def update(self):
        if self.game_state == GAME_STATE_PLAYING:
            # 更新弹珠物理
            self.ball.update()
            
            # 检查边界碰撞
            self.check_boundary_collision()
            
            # 检查挡板碰撞
            self.check_flipper_collision()
            
            # 检查旋转障碍碰撞
            self.check_rotating_obstacle_collision()
            
            # 检查得分区域碰撞
            self.check_score_zone_collision()
            
            # 检查掉落
            if self.ball.position[1] > SCREEN_HEIGHT + BALL_RADIUS:
                self.ball_lost()
        
        # 更新挡板
        self.left_flipper.update(self.left_flipper_key)
        self.right_flipper.update(self.right_flipper_key)
        
        # 更新弹簧发射器
        if self.game_state == GAME_STATE_READY:
            self.launcher.update(self.launch_key)
        
        # 更新旋转障碍
        for obstacle in self.rotating_obstacles:
            obstacle.update()
        
        # 更新奖励灯
        for light in self.reward_lights:
            light.update()
        
        # 更新连击系统
        self.combo_system.update()
    
    def check_boundary_collision(self):
        # 墙壁碰撞
        if self.ball.position[0] - BALL_RADIUS < 0 or self.ball.position[0] + BALL_RADIUS > SCREEN_WIDTH:
            self.ball.velocity = (
                -self.ball.velocity[0] * BOUNCE_DAMPING,
                self.ball.velocity[1]
            )
            # 确保弹珠在边界内
            if self.ball.position[0] - BALL_RADIUS < 0:
                self.ball.position = (BALL_RADIUS, self.ball.position[1])
            else:
                self.ball.position = (SCREEN_WIDTH - BALL_RADIUS, self.ball.position[1])
        
        # 顶部碰撞
        if self.ball.position[1] - BALL_RADIUS < 0:
            self.ball.velocity = (
                self.ball.velocity[0],
                -self.ball.velocity[1] * BOUNCE_DAMPING
            )
            self.ball.position = (self.ball.position[0], BALL_RADIUS)
    
    def check_flipper_collision(self):
        # 左挡板碰撞
        flipper_rect = self.left_flipper.get_rect()
        ball_rect = pygame.Rect(
            self.ball.position[0] - BALL_RADIUS,
            self.ball.position[1] - BALL_RADIUS,
            BALL_RADIUS * 2,
            BALL_RADIUS * 2
        )
        
        if ball_rect.colliderect(flipper_rect):
            # 计算反弹方向
            if self.left_flipper.is_active:
                # 挡板正在激活时给予更强的反弹
                self.ball.velocity = (
                    self.ball.velocity[0] * 0.5 + 3,
                    -abs(self.ball.velocity[1]) * 1.2 - 5
                )
            else:
                self.ball.velocity = (
                    self.ball.velocity[0] * BOUNCE_DAMPING,
                    -abs(self.ball.velocity[1]) * BOUNCE_DAMPING
                )
        
        # 右挡板碰撞
        flipper_rect = self.right_flipper.get_rect()
        if ball_rect.colliderect(flipper_rect):
            if self.right_flipper.is_active:
                self.ball.velocity = (
                    self.ball.velocity[0] * 0.5 - 3,
                    -abs(self.ball.velocity[1]) * 1.2 - 5
                )
            else:
                self.ball.velocity = (
                    self.ball.velocity[0] * BOUNCE_DAMPING,
                    -abs(self.ball.velocity[1]) * BOUNCE_DAMPING
                )
    
    def check_rotating_obstacle_collision(self):
        for obstacle in self.rotating_obstacles:
            # 简单的矩形碰撞检测
            obstacle_rect = obstacle.get_rect()
            ball_rect = pygame.Rect(
                self.ball.position[0] - BALL_RADIUS,
                self.ball.position[1] - BALL_RADIUS,
                BALL_RADIUS * 2,
                BALL_RADIUS * 2
            )
            
            if ball_rect.colliderect(obstacle_rect):
                # 根据障碍旋转方向改变弹珠速度
                rotation_effect = obstacle.rotation_speed * 10
                self.ball.velocity = (
                    -self.ball.velocity[0] * 0.8 + rotation_effect,
                    -self.ball.velocity[1] * 0.8
                )
                # 触发奖励灯
                self.trigger_reward_lights()
                # 增加连击
                self.combo_system.increment()
    
    def check_score_zone_collision(self):
        for zone in self.score_zones:
            distance = ((self.ball.position[0] - zone.position[0]) ** 2 + 
                       (self.ball.position[1] - zone.position[1]) ** 2) ** 0.5
            
            if distance < BALL_RADIUS + zone.radius:
                # 计算得分
                combo_multiplier = self.combo_system.get_multiplier()
                points = int(zone.points * combo_multiplier)
                self.score += points
                
                # 触发效果
                zone.trigger()
                self.trigger_reward_lights()
                self.combo_system.increment()
                
                # 反弹弹珠
                dx = self.ball.position[0] - zone.position[0]
                dy = self.ball.position[1] - zone.position[1]
                if dx == 0 and dy == 0:
                    dx = 1
                length = (dx**2 + dy**2)**0.5
                self.ball.velocity = (
                    (dx / length) * abs(self.ball.velocity[0]) * 1.2,
                    (dy / length) * abs(self.ball.velocity[1]) * 1.2
                )
    
    def trigger_reward_lights(self):
        for light in self.reward_lights:
            light.trigger()
    
    def ball_lost(self):
        self.balls -= 1
        if self.balls <= 0:
            self.game_state = GAME_STATE_OVER
            if self.score > self.high_score:
                self.high_score = self.score
        else:
            self.game_state = GAME_STATE_READY
            self.combo_system.reset()
    
    def reset_game(self):
        self.game_state = GAME_STATE_READY
        self.score = 0
        self.balls = INITIAL_BALLS
        self.combo_system.reset()
        for zone in self.score_zones:
            zone.reset()
    
    def draw(self):
        # 绘制桌面背景
        self.table.draw()
        
        # 绘制得分区域
        for zone in self.score_zones:
            zone.draw(self.screen)
        
        # 绘制旋转障碍
        for obstacle in self.rotating_obstacles:
            obstacle.draw(self.screen)
        
        # 绘制挡板
        self.left_flipper.draw(self.screen)
        self.right_flipper.draw(self.screen)
        
        # 绘制弹簧发射器
        self.launcher.draw(self.screen)
        
        # 绘制奖励灯
        for light in self.reward_lights:
            light.draw(self.screen)
        
        # 绘制弹珠
        if self.game_state == GAME_STATE_PLAYING:
            self.ball.draw(self.screen)
        
        # 绘制UI
        self.draw_ui()
    
    def draw_ui(self):
        # 得分
        score_text = self.font.render(f"得分: {self.score}", True, WHITE)
        self.screen.blit(score_text, (20, 20))
        
        # 最高得分
        high_score_text = self.small_font.render(f"最高分: {self.high_score}", True, GOLD)
        self.screen.blit(high_score_text, (20, 60))
        
        # 剩余球数
        balls_text = self.small_font.render(f"球数: {self.balls}", True, WHITE)
        self.screen.blit(balls_text, (20, 90))
        
        # 连击
        if self.combo_system.combo_count > 1:
            combo_text = self.font.render(f"连击: {self.combo_system.combo_count}x", True, RED)
            self.screen.blit(combo_text, (SCREEN_WIDTH - 200, 20))
            multiplier_text = self.small_font.render(
                f"倍率: {self.combo_system.get_multiplier()}x", 
                True, ORANGE
            )
            self.screen.blit(multiplier_text, (SCREEN_WIDTH - 200, 60))
        
        # 游戏状态
        if self.game_state == GAME_STATE_READY:
            ready_text = self.font.render("按空格键发射弹珠", True, GREEN)
            text_rect = ready_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(ready_text, text_rect)
            
            # 显示发射力度
            power_text = self.small_font.render(
                f"发射力度: {int(self.launcher.power * 100 / MAX_LAUNCH_POWER)}%", 
                True, YELLOW
            )
            power_rect = power_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
            self.screen.blit(power_text, power_rect)
        
        elif self.game_state == GAME_STATE_OVER:
            game_over_text = self.font.render("游戏结束", True, RED)
            text_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
            self.screen.blit(game_over_text, text_rect)
            
            final_score_text = self.font.render(f"最终得分: {self.score}", True, WHITE)
            final_rect = final_score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(final_score_text, final_rect)
            
            restart_text = self.small_font.render("按R键重新开始", True, GREEN)
            restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
            self.screen.blit(restart_text, restart_rect)
    
    def run(self):
        while True:
            self.handle_events()
            self.update()
            self.draw()
            
            pygame.display.flip()
            self.clock.tick(FPS)

if __name__ == "__main__":
    game = PinballGame()
    game.run()
