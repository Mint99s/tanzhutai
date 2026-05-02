import pygame
import sys
import math
from config import *
from physics import Ball
from flipper import Flipper
from launcher import Launcher
from obstacle import RotatingObstacle
from score_zone import ScoreZone
from reward_light import RewardLight
from combo_system import ComboSystem
from table import Table
from walls import Wall, create_playfield_walls

class PinballGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Pinball Game")
        self.clock = pygame.time.Clock()
        
        try:
            self.font = pygame.font.Font("C:/Windows/Fonts/msyh.ttc", FONT_SIZE)
            self.small_font = pygame.font.Font("C:/Windows/Fonts/msyh.ttc", SMALL_FONT_SIZE)
        except:
            try:
                self.font = pygame.font.Font("C:/Windows/Fonts/simhei.ttf", FONT_SIZE)
                self.small_font = pygame.font.Font("C:/Windows/Fonts/simhei.ttf", SMALL_FONT_SIZE)
            except:
                self.font = pygame.font.Font(None, FONT_SIZE)
                self.small_font = pygame.font.Font(None, SMALL_FONT_SIZE)
        
        self.table = Table(self.screen)
        self.ball = Ball()
        self.left_flipper = Flipper(FLIPPER_LEFT_POS, True)
        self.right_flipper = Flipper(FLIPPER_RIGHT_POS, False)
        self.launcher = Launcher()
        self.combo_system = ComboSystem()
        
        self.walls = create_playfield_walls()
        
        self.rotating_obstacles = [
            RotatingObstacle((PLAYFIELD_LEFT + 150, 320), ROTATING_OBSTACLE_SIZE),
            RotatingObstacle((PLAYFIELD_RIGHT - 150, 320), ROTATING_OBSTACLE_SIZE),
            RotatingObstacle((SCREEN_WIDTH // 2, 480), ROTATING_OBSTACLE_SIZE)
        ]
        
        self.score_zones = [
            ScoreZone((PLAYFIELD_LEFT + 100, 220), SCORE_ZONE_RADIUS, GREEN, 100),
            ScoreZone((PLAYFIELD_RIGHT - 100, 400), SCORE_ZONE_RADIUS, BLUE, 200),
            ScoreZone((SCREEN_WIDTH // 2, 300), SCORE_ZONE_RADIUS, YELLOW, 300),
            ScoreZone((PLAYFIELD_LEFT + 120, 500), SCORE_ZONE_RADIUS, RED, 500),
            ScoreZone((PLAYFIELD_RIGHT - 120, 500), SCORE_ZONE_RADIUS, PURPLE, 400)
        ]
        
        self.reward_lights = []
        light_positions = [
            (PLAYFIELD_LEFT + 60, PLAYFIELD_TOP + 40),
            (PLAYFIELD_LEFT + 140, PLAYFIELD_TOP + 30),
            (PLAYFIELD_LEFT + 220, PLAYFIELD_TOP + 40),
            (LAUNCH_CHANNEL_LEFT - 40, PLAYFIELD_TOP + 40),
            (LAUNCH_CHANNEL_LEFT - 120, PLAYFIELD_TOP + 30),
            (LAUNCH_CHANNEL_LEFT - 200, PLAYFIELD_TOP + 40)
        ]
        for i, pos in enumerate(light_positions):
            self.reward_lights.append(RewardLight(pos, REWARD_LIGHT_RADIUS, REWARD_LIGHT_COLORS[i]))
        
        self.game_state = GAME_STATE_READY
        self.score = 0
        self.balls = INITIAL_BALLS
        self.high_score = 0
        
        self.left_flipper_key = False
        self.right_flipper_key = False
        self.launch_key = False
        
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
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
        dx = -2.5
        dy = -power * 0.5
        self.ball.reset(
            (LAUNCHER_POS[0] + LAUNCHER_WIDTH // 2, LAUNCHER_POS[1] - BALL_RADIUS),
            (dx, dy)
        )
        self.game_state = GAME_STATE_PLAYING
    
    def update(self):
        if self.game_state == GAME_STATE_PLAYING:
            self.ball.update()
            
            self.check_wall_collision()
            
            self.check_flipper_collision()
            
            self.check_rotating_obstacle_collision()
            
            self.check_score_zone_collision()
            
            self.check_drain()
        
        self.left_flipper.update(self.left_flipper_key)
        self.right_flipper.update(self.right_flipper_key)
        
        if self.game_state == GAME_STATE_READY:
            self.launcher.update(self.launch_key)
        
        for obstacle in self.rotating_obstacles:
            obstacle.update()
        
        for light in self.reward_lights:
            light.update()
        
        self.combo_system.update()
    
    def check_wall_collision(self):
        ball_pos = self.ball.position
        ball_vel = self.ball.velocity
        
        for wall in self.walls:
            collided, closest_point, dist_vector = wall.check_collision(ball_pos, BALL_RADIUS)
            
            if collided:
                nx, ny = wall.get_normal()
                
                dot = ball_vel[0] * nx + ball_vel[1] * ny
                
                if dot < 0:
                    new_vx = ball_vel[0] - 2 * dot * nx
                    new_vy = ball_vel[1] - 2 * dot * ny
                    
                    self.ball.velocity = (
                        new_vx * WALL_BOUNCE_DAMPING,
                        new_vy * WALL_BOUNCE_DAMPING
                    )
                    
                    dist_len = math.sqrt(dist_vector[0]**2 + dist_vector[1]**2)
                    if dist_len > 0:
                        overlap = BALL_RADIUS + wall.thickness/2 - dist_len
                        self.ball.position = (
                            ball_pos[0] + (dist_vector[0] / dist_len) * overlap,
                            ball_pos[1] + (dist_vector[1] / dist_len) * overlap
                        )
    
    def check_flipper_collision(self):
        ball_pos = self.ball.position
        ball_vel = self.ball.velocity
        
        for flipper in [self.left_flipper, self.right_flipper]:
            flipper_points = flipper.get_line_points()
            if not flipper_points:
                continue
            
            (fx1, fy1), (fx2, fy2) = flipper_points
            
            dx = fx2 - fx1
            dy = fy2 - fy1
            length2 = dx * dx + dy * dy
            
            if length2 == 0:
                continue
            
            t = ((ball_pos[0] - fx1) * dx + (ball_pos[1] - fy1) * dy) / length2
            t = max(0, min(1, t))
            
            closest_x = fx1 + t * dx
            closest_y = fy1 + t * dy
            
            dist_x = ball_pos[0] - closest_x
            dist_y = ball_pos[1] - closest_y
            distance = math.sqrt(dist_x * dist_x + dist_y * dist_y)
            
            if distance < BALL_RADIUS + FLIPPER_HEIGHT / 2:
                if distance > 0:
                    nx = dist_x / distance
                    ny = dist_y / distance
                else:
                    nx = 0
                    ny = -1
                
                dot = ball_vel[0] * nx + ball_vel[1] * ny
                
                if dot < 0:
                    if flipper.is_active:
                        bounce_multiplier = 1.6
                        added_velocity = -10
                        
                        if flipper.is_left:
                            side_force = 5
                        else:
                            side_force = -5
                        
                        new_vx = (ball_vel[0] - 2 * dot * nx) * bounce_multiplier + side_force
                        new_vy = (ball_vel[1] - 2 * dot * ny) * bounce_multiplier + added_velocity
                    else:
                        new_vx = (ball_vel[0] - 2 * dot * nx) * BOUNCE_DAMPING
                        new_vy = (ball_vel[1] - 2 * dot * ny) * BOUNCE_DAMPING
                    
                    speed = math.sqrt(new_vx**2 + new_vy**2)
                    if speed > MAX_SPEED:
                        scale = MAX_SPEED / speed
                        new_vx *= scale
                        new_vy *= scale
                    
                    self.ball.velocity = (new_vx, new_vy)
                    
                    overlap = BALL_RADIUS + FLIPPER_HEIGHT / 2 - distance
                    if distance > 0:
                        self.ball.position = (
                            ball_pos[0] + nx * overlap,
                            ball_pos[1] + ny * overlap
                        )
    
    def check_rotating_obstacle_collision(self):
        ball_pos = self.ball.position
        
        for obstacle in self.rotating_obstacles:
            obs_pos = obstacle.position
            obs_radius = obstacle.size // 2
            
            dx = ball_pos[0] - obs_pos[0]
            dy = ball_pos[1] - obs_pos[1]
            distance = math.sqrt(dx * dx + dy * dy)
            
            if distance < BALL_RADIUS + obs_radius:
                if distance > 0:
                    nx = dx / distance
                    ny = dy / distance
                else:
                    nx = 0
                    ny = -1
                
                ball_vel = self.ball.velocity
                dot = ball_vel[0] * nx + ball_vel[1] * ny
                
                rotation_effect = 3 if obstacle.rotation_speed > 0 else -3
                
                new_vx = (ball_vel[0] - 2 * dot * nx) * 0.95 + rotation_effect
                new_vy = (ball_vel[1] - 2 * dot * ny) * 0.95
                
                self.ball.velocity = (new_vx, new_vy)
                
                overlap = BALL_RADIUS + obs_radius - distance
                self.ball.position = (
                    ball_pos[0] + nx * overlap,
                    ball_pos[1] + ny * overlap
                )
                
                obstacle.trigger_hit()
                self.trigger_reward_lights()
                self.combo_system.increment()
    
    def check_score_zone_collision(self):
        ball_pos = self.ball.position
        
        for zone in self.score_zones:
            dx = ball_pos[0] - zone.position[0]
            dy = ball_pos[1] - zone.position[1]
            distance = math.sqrt(dx * dx + dy * dy)
            
            if distance < BALL_RADIUS + zone.radius:
                if distance > 0:
                    nx = dx / distance
                    ny = dy / distance
                else:
                    nx = 0
                    ny = -1
                
                combo_multiplier = self.combo_system.get_multiplier()
                points = int(zone.points * combo_multiplier)
                self.score += points
                
                zone.trigger()
                self.trigger_reward_lights()
                self.combo_system.increment()
                
                ball_vel = self.ball.velocity
                dot = ball_vel[0] * nx + ball_vel[1] * ny
                new_vx = (ball_vel[0] - 2 * dot * nx) * 1.15
                new_vy = (ball_vel[1] - 2 * dot * ny) * 1.15
                
                self.ball.velocity = (new_vx, new_vy)
                
                overlap = BALL_RADIUS + zone.radius - distance
                self.ball.position = (
                    ball_pos[0] + nx * overlap,
                    ball_pos[1] + ny * overlap
                )
    
    def check_drain(self):
        ball_pos = self.ball.position
        
        if ball_pos[1] > SCREEN_HEIGHT - 50:
            if DRAIN_LEFT < ball_pos[0] < DRAIN_RIGHT:
                self.ball_lost()
            elif ball_pos[1] > SCREEN_HEIGHT + 100:
                self.ball_lost()
    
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
        self.table.draw()
        
        for wall in self.walls:
            wall.draw(self.screen)
        
        for zone in self.score_zones:
            zone.draw(self.screen)
        
        for obstacle in self.rotating_obstacles:
            obstacle.draw(self.screen)
        
        self.left_flipper.draw(self.screen)
        self.right_flipper.draw(self.screen)
        
        self.launcher.draw(self.screen)
        
        for light in self.reward_lights:
            light.draw(self.screen)
        
        if self.game_state == GAME_STATE_PLAYING:
            self.ball.draw(self.screen)
        
        self.draw_ui()
    
    def draw_ui(self):
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (20, 20))
        
        high_score_text = self.small_font.render(f"High Score: {self.high_score}", True, GOLD)
        self.screen.blit(high_score_text, (20, 60))
        
        balls_text = self.small_font.render(f"Balls: {self.balls}", True, WHITE)
        self.screen.blit(balls_text, (20, 90))
        
        if self.combo_system.combo_count > 1:
            combo_text = self.font.render(f"Combo: {self.combo_system.combo_count}x", True, RED)
            self.screen.blit(combo_text, (SCREEN_WIDTH - 200, 20))
            multiplier_text = self.small_font.render(
                f"Multiplier: {self.combo_system.get_multiplier()}x", 
                True, ORANGE
            )
            self.screen.blit(multiplier_text, (SCREEN_WIDTH - 200, 60))
        
        if self.game_state == GAME_STATE_READY:
            ready_text = self.font.render("Press SPACE to launch", True, GREEN)
            text_rect = ready_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(ready_text, text_rect)
            
            power_text = self.small_font.render(
                f"Power: {int(self.launcher.power * 100 / MAX_LAUNCH_POWER)}%", 
                True, YELLOW
            )
            power_rect = power_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
            self.screen.blit(power_text, power_rect)
        
        elif self.game_state == GAME_STATE_OVER:
            game_over_text = self.font.render("Game Over", True, RED)
            text_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
            self.screen.blit(game_over_text, text_rect)
            
            final_score_text = self.font.render(f"Final Score: {self.score}", True, WHITE)
            final_rect = final_score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(final_score_text, final_rect)
            
            restart_text = self.small_font.render("Press R to restart", True, GREEN)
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
