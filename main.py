"""
BRICK BREAKER GAME
Made By: Fahad Lukoda (VU-BSF-2411-1434-DAY) & Witty Shaluah Namugerwa (VU-BSF-2311-0649-DAY)
"""

import pygame
import sys
import json
import os
from enum import Enum

# GAME ARCHITECTURE: State Management

class GameState(Enum):
    START_MENU = 1
    GAMEPLAY = 2
    PAUSED = 3
    GAME_OVER = 4
    WIN_SCREEN = 5
    INSTRUCTIONS = 6

# INITIALIZATION
class BrickBreakerGame:
    def __init__(self):
        pygame.init()
        
        # Game window
        self.WIDTH = 800
        self.HEIGHT = 600
        self.screen = pygame.display.set_mode((self.WIDTH, self.HEIGHT))
        pygame.display.set_caption("Crystal Defender - Brick Breaker")
        
        self.clock = pygame.time.Clock()
        self.FPS = 60
        
        # ENHANCED UI DESIGN - More cohesive color scheme
        self.COLORS = {
            'background': (10, 20, 40),          # Dark blue background
            'background_light': (20, 40, 80),    # Lighter blue for panels
            'text': (100, 255, 255),            # Cyan text
            'text_highlight': (255, 255, 200),   # Light yellow for highlights
            'button': (255, 100, 0),            # Orange buttons
            'button_hover': (255, 150, 50),     # Brighter orange on hover
            'button_shadow': (200, 80, 0),      # Darker orange for shadows
            'hud': (255, 255, 255),             # White HUD elements
            'brick_red': (255, 80, 80),         # Red bricks
            'brick_blue': (80, 160, 255),       # Blue bricks
            'brick_green': (80, 255, 120),      # Green bricks
            'brick_yellow': (255, 255, 80),     # Yellow bricks
            'paddle': (0, 200, 255),            # Cyan paddle
            'ball': (255, 255, 255),            # White ball
            'panel_bg': (20, 40, 80, 200),      # Semi-transparent panel background
            'crystal_glow': (100, 200, 255, 100) # Crystal glow effect
        }
        
        # Fonts - More varied sizes for better hierarchy
        self.font_title = pygame.font.Font(None, 84)
        self.font_large = pygame.font.Font(None, 64)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 36)
        self.font_tiny = pygame.font.Font(None, 28)
        self.font_smaller = pygame.font.Font(None, 22)
        
        # GAME VARIABLES
        self.state = GameState.START_MENU
        self.score = 0
        self.high_score = self.load_high_score()
        self.lives = 3
        self.level = 1
        self.remaining_bricks = 0
        
        # GAME OBJECTS
        # Paddle (Module: paddle movement)
        self.paddle_width = 100
        self.paddle_height = 20
        self.paddle_x = self.WIDTH // 2 - self.paddle_width // 2
        self.paddle_y = self.HEIGHT - 40
        self.paddle_speed = 8
        
        # Ball (Module: ball physics)
        self.ball_radius = 10
        self.ball_x = self.WIDTH // 2
        self.ball_y = self.HEIGHT // 2
        self.ball_speed_x = 4
        self.ball_speed_y = -4
        self.ball_stuck = True  
        
        # Bricks (Module: brick handling)
        self.bricks = []
        self.create_bricks()
        
        # Enhanced UI Buttons with better positioning
        self.buttons = {
            'play': {'rect': pygame.Rect(300, 320, 200, 60), 'text': 'PLAY'},
            'instructions': {'rect': pygame.Rect(300, 400, 200, 60), 'text': 'INSTRUCTIONS'},
            'quit': {'rect': pygame.Rect(300, 480, 200, 60), 'text': 'QUIT'},
            'restart': {'rect': pygame.Rect(250, 350, 300, 60), 'text': 'PLAY AGAIN'},
            'menu': {'rect': pygame.Rect(250, 430, 300, 60), 'text': 'MAIN MENU'}
        }
        
        # Mouse position for button hover
        self.mouse_pos = (0, 0)
        
        # GAME NARRATIVE CONTEXT
        self.narrative = {
            'title': "CRYSTAL DEFENDER",
            'story': "Protect the Crystal Spire from the Chaos Orb!\n\n"
                    "Break the corrupted crystal shields to restore peace.\n"
                    "Each broken brick releases magical energy (points).",
            'goal': "Defend the kingdom by breaking all corrupted crystals!"
        }
        
        self.running = True
    
    # ENHANCED UI: Button drawing with effects
    def draw_button(self, button_rect, text, is_hovered=False):
        """Draw a button with shadow and hover effects"""
        # Shadow
        shadow_rect = button_rect.move(4, 4)
        pygame.draw.rect(self.screen, self.COLORS['button_shadow'], shadow_rect, border_radius=12)
        
        # Button background
        color = self.COLORS['button_hover'] if is_hovered else self.COLORS['button']
        pygame.draw.rect(self.screen, color, button_rect, border_radius=12)
        
        # Button border
        border_color = self.COLORS['text_highlight'] if is_hovered else self.COLORS['text']
        pygame.draw.rect(self.screen, border_color, button_rect, 3, border_radius=12)
        
        # Button text
        text_surface = self.font_small.render(text, True, self.COLORS['text_highlight'])
        text_rect = text_surface.get_rect(center=button_rect.center)
        self.screen.blit(text_surface, text_rect)
        
        # Glow effect on hover
        if is_hovered:
            glow_surf = pygame.Surface((button_rect.width + 20, button_rect.height + 20), pygame.SRCALPHA)
            pygame.draw.rect(glow_surf, (255, 200, 100, 50), glow_surf.get_rect(), border_radius=16)
            self.screen.blit(glow_surf, (button_rect.x - 10, button_rect.y - 10))
    
    # ENHANCED UI: Panel drawing
    def draw_panel(self, rect, alpha=200):
        """Draw a semi-transparent panel"""
        panel_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        panel_surf.fill((self.COLORS['panel_bg'][0], 
                         self.COLORS['panel_bg'][1], 
                         self.COLORS['panel_bg'][2], 
                         alpha))
        self.screen.blit(panel_surf, rect)
        pygame.draw.rect(self.screen, self.COLORS['text'], rect, 2, border_radius=10)

    # BRICK MODULE: Brick creation and management
    def create_bricks(self):
        """Create brick layout - Different types for progression"""
        self.bricks = []
        brick_width = 70
        brick_height = 25
        rows = 6
        cols = 10
        
        # Center the grid
        total_width = cols * (brick_width + 5) - 5
        start_x = (self.WIDTH - total_width) // 2
        
        for row in range(rows):
            for col in range(cols):
                brick_x = start_x + col * (brick_width + 5)
                brick_y = 80 + row * (brick_height + 5)  # Moved down to make space for HUD
                rect = pygame.Rect(brick_x, brick_y, brick_width, brick_height)
                
                # MECHANICS: Different brick types with different properties
                if row < 2:  # Top rows: Standard bricks (1 hit)
                    brick_type = {
                        'rect': rect,
                        'color': self.COLORS['brick_red'],
                        'hits_required': 1,
                        'hits_taken': 0,
                        'points': 100,
                        'type': 'standard'
                    }
                elif row < 4:  # Middle rows: Tough bricks (2 hits)
                    brick_type = {
                        'rect': rect,
                        'color': self.COLORS['brick_blue'],
                        'hits_required': 2,
                        'hits_taken': 0,
                        'points': 250,
                        'type': 'tough'
                    }
                else:  # Bottom rows: Hard bricks (3 hits)
                    brick_type = {
                        'rect': rect,
                        'color': self.COLORS['brick_green'],
                        'hits_required': 3,
                        'hits_taken': 0,
                        'points': 500,
                        'type': 'reinforced'
                    }
                
                self.bricks.append(brick_type)
        
        self.remaining_bricks = len(self.bricks)

    # COLLISION MODULE
    def check_collisions(self):
        # Create rectangles for collision detection
        paddle_rect = pygame.Rect(self.paddle_x, self.paddle_y, 
                                 self.paddle_width, self.paddle_height)
        ball_rect = pygame.Rect(self.ball_x - self.ball_radius,
                               self.ball_y - self.ball_radius,
                               self.ball_radius * 2, self.ball_radius * 2)
        
        # COLLISION: Ball with walls
        if self.ball_x <= self.ball_radius or self.ball_x >= self.WIDTH - self.ball_radius:
            self.ball_speed_x *= -1 
        
        if self.ball_y <= self.ball_radius:
            self.ball_speed_y *= -1  
        
        # COLLISION: Ball with paddle (advanced physics)
        if ball_rect.colliderect(paddle_rect) and self.ball_speed_y > 0:
            hit_pos = (self.ball_x - self.paddle_x) / self.paddle_width
            
            angle = 120 + (hit_pos * 120) 
            angle_rad = angle * 3.14159 / 180
            
            speed = 5  
            self.ball_speed_x = speed * pygame.math.Vector2(1, 0).rotate(angle).x
            self.ball_speed_y = -abs(speed * pygame.math.Vector2(0, 1).rotate(angle).y)
            
            self.ball_y = self.paddle_y - self.ball_radius
        
        # COLLISION: Ball with bricks
        for brick in self.bricks[:]:  
            if ball_rect.colliderect(brick['rect']):
                brick['hits_taken'] += 1

                if brick['hits_taken'] >= brick['hits_required']:
                    self.bricks.remove(brick)
                    self.remaining_bricks -= 1
                    self.score += brick['points']
            
                    if self.score > self.high_score:
                        self.high_score = self.score
                        self.save_high_score()
                self.ball_speed_y *= -1
                
                self.ball_speed_x += pygame.math.Vector2(1, 0).rotate(
                    pygame.time.get_ticks() % 360).x * 0.5
                
                break  
        
        # RULES: Ball falls below paddle (Player loses)
        if self.ball_y > self.HEIGHT:
            self.lives -= 1
            
            if self.lives <= 0:
                self.state = GameState.GAME_OVER
            else:
                self.ball_stuck = True
                self.ball_x = self.WIDTH // 2
                self.ball_y = self.HEIGHT // 2
                self.ball_speed_x = 4
                self.ball_speed_y = -4
        
        # WIN CONDITION: All bricks destroyed
        if self.remaining_bricks <= 0:
            self.state = GameState.WIN_SCREEN

    # PADDLE MODULE: Movement and controls
    def move_paddle(self):
        """
        RULES: Paddle movement with keyboard input
        - Left arrow / 'A': Move left
        - Right arrow / 'D': Move right
        - Stays within screen boundaries
        """
        keys = pygame.key.get_pressed()
        
        # Move left
        if (keys[pygame.K_LEFT] or keys[pygame.K_a]) and self.paddle_x > 0:
            self.paddle_x -= self.paddle_speed
        
        # Move right
        if (keys[pygame.K_RIGHT] or keys[pygame.K_d]) and self.paddle_x < self.WIDTH - self.paddle_width:
            self.paddle_x += self.paddle_speed

    # BALL MODULE: Physics and movement
    def move_ball(self):
        """Ball movement physics"""
        if not self.ball_stuck:
            self.ball_x += self.ball_speed_x
            self.ball_y += self.ball_speed_y
        else:
            # Ball follows paddle when stuck
            self.ball_x = self.paddle_x + self.paddle_width // 2
            self.ball_y = self.paddle_y - self.ball_radius

    # ENHANCED UI MODULE: Start Menu with better layout
    def draw_start_menu(self):
        """
        ENHANCED UI DESIGN: Start menu with improved layout
        - Better spacing between elements
        - Panel for story text
        - Better visual hierarchy
        """
        # Background with subtle effect
        self.screen.fill(self.COLORS['background'])
        
        # Draw decorative elements
        for i in range(20):
            x = (pygame.time.get_ticks() // 20 + i * 50) % (self.WIDTH + 100) - 50
            y = 100 + 20 * (i % 3)
            pygame.draw.circle(self.screen, (50, 100, 150, 50), (x, y), 10)
        
        # Title with glow effect
        title = self.font_title.render(self.narrative['title'], True, self.COLORS['text'])
        title_shadow = self.font_title.render(self.narrative['title'], True, (0, 150, 255))
        
        # Draw shadow
        self.screen.blit(title_shadow, (self.WIDTH//2 - title.get_width()//2 + 3, 83))
        self.screen.blit(title, (self.WIDTH//2 - title.get_width()//2, 80))
        
        # Story panel
        story_panel = pygame.Rect(150, 170, 500, 130)
        self.draw_panel(story_panel)
        
        # Story text
        story_lines = self.narrative['story'].split('\n')
        for i, line in enumerate(story_lines):
            story_text = self.font_smaller.render(line, True, (200, 230, 255))
            self.screen.blit(story_text, 
                           (self.WIDTH//2 - story_text.get_width()//2, 180 + i*30))
        
        # Buttons with hover effects
        for button_id, button in self.buttons.items():
            if button_id in ['play', 'instructions', 'quit']:
                is_hovered = button['rect'].collidepoint(self.mouse_pos)
                self.draw_button(button['rect'], button['text'], is_hovered)
        
        # High score display with panel
        hs_panel = pygame.Rect(300, 250, 200, 40)
        self.draw_panel(hs_panel, 150)
        hs_text = self.font_smaller.render(f"High Score: {self.high_score}", True, self.COLORS['text_highlight'])
        self.screen.blit(hs_text, (hs_panel.centerx - hs_text.get_width()//2,
                                   hs_panel.centery - hs_text.get_height()//2))
        
        # Developer credits
        credits = self.font_smaller.render("By Fahad & Witty", True, (150, 200, 255))
        self.screen.blit(credits, (self.WIDTH//2 - credits.get_width()//2, 550))

    def draw_instructions(self):
        """Enhanced Instructions screen"""
        self.screen.fill(self.COLORS['background'])
        
        # Title
        title = self.font_large.render("INSTRUCTIONS", True, self.COLORS['text'])
        self.screen.blit(title, (self.WIDTH//2 - title.get_width()//2, 50))
        
        # Main instruction panel
        instructions_panel = pygame.Rect(50, 120, 700, 400)
        self.draw_panel(instructions_panel)
        
        instructions = [
            "CONTROLS:",
            "← → or A D : Move paddle",
            "SPACE       : Launch ball",
            "P           : Pause game",
            "ESC         : Quit to menu",
            "",
            "GAME RULES:",
            "- Break all bricks to win",
            "- Don't let ball fall below paddle",
            "- Different bricks give different points:",
            "  • Red: 100 points (1 hit)",
            "  • Blue: 250 points (2 hits)",
            "  • Green: 500 points (3 hits)",
            "",
            "NARRATIVE:",
            self.narrative['goal']
        ]
        
        for i, line in enumerate(instructions):
            color = self.COLORS['text_highlight'] if i in [0, 6, 12] else self.COLORS['text']
            text = self.font_smaller.render(line, True, color)
            self.screen.blit(text, (self.WIDTH//2 - text.get_width()//2, 140 + i*25))
        
        # Back button
        back_rect = pygame.Rect(self.WIDTH//2 - 100, 530, 200, 60)
        is_hovered = back_rect.collidepoint(self.mouse_pos)
        self.draw_button(back_rect, "BACK TO MENU", is_hovered)
        
        # Check for back button click
        if pygame.mouse.get_pressed()[0] and back_rect.collidepoint(self.mouse_pos):
            self.state = GameState.START_MENU

    def draw_gameplay(self):
        """
        ENHANCED UI DESIGN: Gameplay HUD
        - Better organized HUD with panels
        - More visual feedback
        """
        # Background
        self.screen.fill(self.COLORS['background'])
        
        # Draw decorative background elements
        for i in range(10):
            x = (i * 80 + pygame.time.get_ticks() // 100) % self.WIDTH
            pygame.draw.circle(self.screen, (30, 60, 100, 30), (x, 300), 30)
        
        # Draw bricks with glow effects
        for brick in self.bricks:
            # Color based on remaining hits
            if brick['type'] == 'tough' and brick['hits_taken'] == 1:
                color = (120, 200, 255)  # Lighter blue when damaged
            elif brick['type'] == 'reinforced':
                if brick['hits_taken'] == 1:
                    color = (120, 255, 170)  # Light green
                elif brick['hits_taken'] == 2:
                    color = (170, 255, 200)  # Lighter green
                else:
                    color = brick['color']
            else:
                color = brick['color']
            
            # Draw brick with border
            pygame.draw.rect(self.screen, color, brick['rect'], border_radius=3)
            pygame.draw.rect(self.screen, self.COLORS['hud'], brick['rect'], 2, border_radius=3)
            
            # Glow effect for multi-hit bricks
            if brick['hits_required'] > 1:
                glow_surf = pygame.Surface((brick['rect'].width + 10, brick['rect'].height + 10), pygame.SRCALPHA)
                pygame.draw.rect(glow_surf, (*color[:3], 50), glow_surf.get_rect(), border_radius=6)
                self.screen.blit(glow_surf, (brick['rect'].x - 5, brick['rect'].y - 5))
            
            # Show hit count for multi-hit bricks
            if brick['hits_required'] > 1:
                hits_left = brick['hits_required'] - brick['hits_taken']
                hit_text = self.font_smaller.render(str(hits_left), True, (0, 0, 0))
                self.screen.blit(hit_text, 
                               (brick['rect'].centerx - hit_text.get_width()//2,
                                brick['rect'].centery - hit_text.get_height()//2))
        
        # Draw paddle with glow
        pygame.draw.rect(self.screen, self.COLORS['paddle'],
                        (self.paddle_x, self.paddle_y,
                         self.paddle_width, self.paddle_height),
                        border_radius=8)
        # Paddle glow
        paddle_glow = pygame.Surface((self.paddle_width + 20, self.paddle_height + 20), pygame.SRCALPHA)
        pygame.draw.rect(paddle_glow, (0, 200, 255, 50), paddle_glow.get_rect(), border_radius=12)
        self.screen.blit(paddle_glow, (self.paddle_x - 10, self.paddle_y - 10))
        
        # Draw ball with glow
        pygame.draw.circle(self.screen, self.COLORS['ball'],
                          (int(self.ball_x), int(self.ball_y)),
                          self.ball_radius)
        # Ball glow
        ball_glow = pygame.Surface((self.ball_radius * 4, self.ball_radius * 4), pygame.SRCALPHA)
        pygame.draw.circle(ball_glow, (255, 255, 255, 50), 
                          (self.ball_radius * 2, self.ball_radius * 2), 
                          self.ball_radius * 2)
        self.screen.blit(ball_glow, (self.ball_x - self.ball_radius * 2, 
                                   self.ball_y - self.ball_radius * 2))
        
        # ENHANCED HUD: Heads-up display with panels
        # Top HUD panel
        hud_panel = pygame.Rect(10, 10, self.WIDTH - 20, 50)
        self.draw_panel(hud_panel, 180)
        
        # Score
        score_text = self.font_small.render(f"SCORE: {self.score}", True, self.COLORS['text_highlight'])
        self.screen.blit(score_text, (30, 25))
        
        # Lives with icons
        lives_text = self.font_small.render(f"LIVES: {self.lives}", True, self.COLORS['text_highlight'])
        self.screen.blit(lives_text, (self.WIDTH - 200, 25))
        for i in range(self.lives):
            pygame.draw.circle(self.screen, (255, 50, 50), (self.WIDTH - 80 + i*25, 30), 8)
        
        # Level in center
        level_text = self.font_small.render(f"LEVEL {self.level}", True, self.COLORS['text_highlight'])
        self.screen.blit(level_text, (self.WIDTH//2 - level_text.get_width()//2, 25))
        
        # Bottom HUD panel for remaining bricks
        brick_panel = pygame.Rect(self.WIDTH//2 - 100, 550, 200, 40)
        self.draw_panel(brick_panel, 180)
        bricks_text = self.font_smaller.render(f"CRYSTALS: {self.remaining_bricks}", True, self.COLORS['text_highlight'])
        self.screen.blit(bricks_text, (brick_panel.centerx - bricks_text.get_width()//2,
                                     brick_panel.centery - bricks_text.get_height()//2))
        
        # Instructions during gameplay
        if self.ball_stuck:
            launch_panel = pygame.Rect(self.WIDTH//2 - 150, self.HEIGHT - 80, 300, 40)
            self.draw_panel(launch_panel)
            launch_text = self.font_smaller.render("PRESS SPACE TO LAUNCH BALL", True, (255, 255, 100))
            self.screen.blit(launch_text, (launch_panel.centerx - launch_text.get_width()//2,
                                         launch_panel.centery - launch_text.get_height()//2))

    def draw_game_over(self):
        """Enhanced Game over screen"""
        # Darker background
        self.screen.fill((20, 10, 30))
        
        # Animated background elements
        for i in range(15):
            x = (i * 60 + pygame.time.get_ticks() // 50) % (self.WIDTH + 100) - 50
            pygame.draw.circle(self.screen, (100, 0, 0, 50), (x, 200), 20)
        
        # Title
        title = self.font_large.render("GAME OVER", True, (255, 80, 80))
        self.screen.blit(title, (self.WIDTH//2 - title.get_width()//2, 100))
        
        # Score panel
        score_panel = pygame.Rect(200, 180, 400, 100)
        self.draw_panel(score_panel)
        
        score_text = self.font_medium.render(f"Final Score: {self.score}", True, (255, 220, 150))
        self.screen.blit(score_text, (self.WIDTH//2 - score_text.get_width()//2, 210))
        
        if self.score == self.high_score:
            hs_panel = pygame.Rect(250, 250, 300, 50)
            self.draw_panel(hs_panel)
            hs_text = self.font_small.render("NEW HIGH SCORE!", True, (255, 255, 0))
            self.screen.blit(hs_text, (self.WIDTH//2 - hs_text.get_width()//2, 265))
        
        # Buttons
        for button_id, button in self.buttons.items():
            if button_id in ['restart', 'menu']:
                is_hovered = button['rect'].collidepoint(self.mouse_pos)
                self.draw_button(button['rect'], button['text'], is_hovered)

    def draw_win_screen(self):
        """Enhanced Win screen"""
        # Victory background
        self.screen.fill((10, 30, 20))
        
        # Animated celebration elements
        for i in range(20):
            angle = pygame.time.get_ticks() / 1000 + i * 0.3
            x = self.WIDTH//2 + int(150 * pygame.math.Vector2(1, 0).rotate(angle * 50).x)
            y = 200 + int(100 * pygame.math.Vector2(0, 1).rotate(angle * 50).y)
            color = (100, 255, 100) if i % 2 == 0 else (150, 255, 200)
            pygame.draw.circle(self.screen, (*color[:3], 100), (x, y), 15)
        
        # Title
        title = self.font_large.render("VICTORY!", True, (100, 255, 100))
        self.screen.blit(title, (self.WIDTH//2 - title.get_width()//2, 80))
        
        # Score panel
        score_panel = pygame.Rect(200, 160, 400, 120)
        self.draw_panel(score_panel)
        
        score_text = self.font_medium.render(f"Score: {self.score}", True, (255, 255, 180))
        self.screen.blit(score_text, (self.WIDTH//2 - score_text.get_width()//2, 180))
        
        level_text = self.font_small.render(f"You completed Level {self.level}!", True, (200, 255, 200))
        self.screen.blit(level_text, (self.WIDTH//2 - level_text.get_width()//2, 230))
        
        # Narrative conclusion
        conclusion = self.font_smaller.render("The Crystal Spire is safe! Kingdom restored!", True, (150, 255, 255))
        self.screen.blit(conclusion, (self.WIDTH//2 - conclusion.get_width()//2, 280))
        
        # Buttons
        for button_id, button in self.buttons.items():
            if button_id in ['restart', 'menu']:
                is_hovered = button['rect'].collidepoint(self.mouse_pos)
                self.draw_button(button['rect'], button['text'], is_hovered)

    # SCORING SYSTEM: High score persistence
    def load_high_score(self):
        """Load high score from file"""
        try:
            if os.path.exists("high_score.txt"):
                with open("high_score.txt", "r") as f:
                    return int(f.read().strip())
        except:
            pass
        return 0
    
    def save_high_score(self):
        """Save high score to file"""
        try:
            with open("high_score.txt", "w") as f:
                f.write(str(self.high_score))
        except:
            pass

    # RISK MANAGEMENT: Difficulty balancing
    def increase_difficulty(self):
        
        # Increase ball speed slightly each level
        self.ball_speed_x *= 1.1
        self.ball_speed_y *= 1.1
        
        # Cap maximum speed
        max_speed = 10
        self.ball_speed_x = max(-max_speed, min(max_speed, self.ball_speed_x))
        self.ball_speed_y = max(-max_speed, min(max_speed, self.ball_speed_y))
        
        # Add more tough bricks in higher levels
        self.level += 1

    # GAME PROGRESSION: Level system
    def next_level(self):
        """Progress to next level"""
        self.increase_difficulty()
        self.create_bricks()
        self.ball_stuck = True
        self.ball_x = self.WIDTH // 2
        self.ball_y = self.HEIGHT // 2

    # EVENT HANDLING
    def handle_events(self):
        """Handle all game events"""
        self.mouse_pos = pygame.mouse.get_pos()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.KEYDOWN:
                # RULES: Keyboard controls
                if self.state == GameState.GAMEPLAY:
                    if event.key == pygame.K_SPACE and self.ball_stuck:
                        self.ball_stuck = False  # Launch ball
                    elif event.key == pygame.K_p:
                        self.state = GameState.PAUSED
                    elif event.key == pygame.K_ESCAPE:
                        self.state = GameState.START_MENU
                        self.reset_game()
                
                elif self.state == GameState.PAUSED:
                    if event.key == pygame.K_p:
                        self.state = GameState.GAMEPLAY
                    elif event.key == pygame.K_ESCAPE:
                        self.state = GameState.START_MENU
                        self.reset_game()
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                # UI: Button clicks
                if self.state == GameState.START_MENU:
                    if self.buttons['play']['rect'].collidepoint(self.mouse_pos):
                        self.state = GameState.GAMEPLAY
                        self.reset_game()
                    elif self.buttons['instructions']['rect'].collidepoint(self.mouse_pos):
                        self.state = GameState.INSTRUCTIONS
                    elif self.buttons['quit']['rect'].collidepoint(self.mouse_pos):
                        self.running = False
                
                elif self.state in [GameState.GAME_OVER, GameState.WIN_SCREEN]:
                    if self.buttons['restart']['rect'].collidepoint(self.mouse_pos):
                        self.state = GameState.GAMEPLAY
                        self.reset_game()
                    elif self.buttons['menu']['rect'].collidepoint(self.mouse_pos):
                        self.state = GameState.START_MENU
                        self.reset_game()

    # GAME RESET
    def reset_game(self):
        """Reset game to initial state"""
        self.score = 0
        self.lives = 3
        self.level = 1
        self.ball_stuck = True
        
        # Reset paddle and ball positions
        self.paddle_x = self.WIDTH // 2 - self.paddle_width // 2
        self.paddle_y = self.HEIGHT - 40
        self.ball_x = self.WIDTH // 2
        self.ball_y = self.HEIGHT // 2
        self.ball_speed_x = 4
        self.ball_speed_y = -4
        
        # Create new bricks
        self.create_bricks()

    # MAIN GAME LOOP
    def run(self):
        """Main game execution loop"""
        while self.running:
            self.handle_events()
            
            # Update based on current state
            if self.state == GameState.GAMEPLAY:
                self.move_paddle()
                self.move_ball()
                self.check_collisions()
            
            # Draw based on current state
            if self.state == GameState.START_MENU:
                self.draw_start_menu()
            elif self.state == GameState.INSTRUCTIONS:
                self.draw_instructions()
            elif self.state == GameState.GAMEPLAY:
                self.draw_gameplay()
            elif self.state == GameState.GAME_OVER:
                self.draw_game_over()
            elif self.state == GameState.WIN_SCREEN:
                self.draw_win_screen()
            elif self.state == GameState.PAUSED:
                self.draw_gameplay()
                # Draw pause overlay
                overlay = pygame.Surface((self.WIDTH, self.HEIGHT), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 180))
                self.screen.blit(overlay, (0, 0))
                
                # Pause panel
                pause_panel = pygame.Rect(200, 200, 400, 200)
                self.draw_panel(pause_panel)
                
                pause_text = self.font_large.render("PAUSED", True, (255, 255, 100))
                self.screen.blit(pause_text, (self.WIDTH//2 - pause_text.get_width()//2, 250))
                
                continue_text = self.font_small.render("Press P to continue", True, (200, 255, 200))
                self.screen.blit(continue_text, (self.WIDTH//2 - continue_text.get_width()//2, 320))
                
                esc_text = self.font_smaller.render("ESC to quit to menu", True, (200, 200, 255))
                self.screen.blit(esc_text, (self.WIDTH//2 - esc_text.get_width()//2, 360))
            
            # Update display and control FPS
            pygame.display.flip()
            self.clock.tick(self.FPS)
        
        pygame.quit()
        sys.exit()

# GAME EXECUTION
if __name__ == "__main__":
    game = BrickBreakerGame()
    game.run()