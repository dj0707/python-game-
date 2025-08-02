import pygame
import random
import sys
import math
import json
import time

# --- Constants for Game Settings and Colors ---
SCREEN_WIDTH = 0
SCREEN_HEIGHT = 0

# A new, more appealing dark theme
BG_COLOR = (25, 25, 45)
GRID_BG_COLOR = (40, 40, 70)
GRID_LINE_COLOR = (70, 70, 110)
TEXT_COLOR = (230, 230, 255)
WORD_LIST_COLOR = (180, 180, 220)
SELECTED_COLOR = (70, 200, 255)
FOUND_COLOR = (0, 255, 128)
STRIKETHROUGH_COLOR = (255, 100, 100)
BUTTON_COLOR = (50, 50, 90)
BUTTON_HOVER_COLOR = (80, 80, 130)
HINT_COLOR = (255, 220, 70)
HINT_BUTTON_HOVER_COLOR = (255, 230, 100)
HOVER_COLOR = (60, 60, 120)
TIMER_COLOR = (255, 200, 0)
SCORE_COLOR = (255, 255, 255)
MESSAGE_BOX_BG_COLOR = (40, 40, 80)
MESSAGE_BOX_BORDER_COLOR = (255, 220, 70)

GRID_SIZE = 15
CELL_SIZE = 40
MAX_LEVELS = 50
# Increased the level time as requested
LEVEL_TIME = 300
INITIAL_HINTS = 5
HISTORY_FILE = "game_history.json"
MAX_HISTORY_ENTRIES = 5

GRID_X_OFFSET = 0
GRID_Y_OFFSET = 0
WORD_LIST_X_OFFSET = 0
WORD_LIST_Y_OFFSET = 0
WORD_LIST_SPACING = 35

# UI button dimensions
BUTTON_SIZE = (120, 50)
HINT_BUTTON_SIZE = (50, 50)
EXIT_BUTTON_SIZE = (120, 50)

# Rects for UI elements, will be set in run()
HINT_BUTTON_RECT = None
PAUSE_PLAY_BUTTON_RECT = None
RESTART_BUTTON_RECT = None
TIMER_TEXT_RECT = None
EXIT_BUTTON_RECT = None

# Custom event for the timer
TIMER_EVENT = pygame.USEREVENT + 1

# Game audio files
# The game now uses different files for the menu and in-game music.
GAME_MUSIC_FILE = "game_music.mp3"
MENU_MUSIC_FILE = "game_music2.mp3"

# A large master list of words for more randomized levels
MASTER_WORD_LIST = [
    "ASTRONAUT", "GALAXY", "PLANET", "STAR", "COMET", "NEBULA", "ORBIT", "TELESCOPE", "UNIVERSE", "CONSTELLATION",
    "SCIENCE", "PYTHON", "CODE", "PROGRAM", "VARIABLE", "FUNCTION", "ALGORITHM", "COMPUTER", "DATA", "NETWORK",
    "OCEAN", "CORAL", "REEF", "WHALE", "DOLPHIN", "SEALIFE", "MARINE", "SEASHELL", "WAVE", "SUBMARINE",
    "MOUNTAIN", "VALLEY", "FOREST", "RIVER", "CAVE", "VOLCANO", "GLACIER", "DESERT", "JUNGLE", "LAKE",
    "HISTORY", "PHARAOH", "GLADIATOR", "EMPIRE", "CASTLE", "VIKING", "KNIGHT", "PIRATE", "ROMAN", "EGYPTIAN",
    "ECLIPSE", "AERODYNAMIC", "QUASAR", "SATELLITE", "COSMOS", "SOLAR", "LUNAR", "GEOMETRY", "PYRAMID", "ARTICHOKE",
    "ELEPHANT", "TELEPHONE", "COMPASS", "SPECTRUM", "KEYBOARD", "DISPLAY", "MOUSE", "PROCESSOR", "GEOGRAPHY",
    "VOLLEYBALL", "FOOTBALL", "BASKETBALL", "SWIMMING", "GYMNASTICS", "SOCCER", "HOCKEY", "TENNIS", "BADMINTON",
    "KITCHEN", "LIVINGROOM", "BEDROOM", "BATHROOM", "GARAGE", "ATTIC", "BASEMENT", "DINING", "PATIO", "HALLWAY",
    "SUMMER", "WINTER", "SPRING", "AUTUMN", "SEASON", "WEATHER", "SNOWFLAKE", "SUNSHINE", "RAINBOW", "THUNDERSTORM",
    "ADVENTURE", "MYSTERY", "THRILLER", "FANTASY", "SCIENCEFICTION", "DRAMA", "COMEDY", "HORROR", "BIOGRAPHY",
    "INVENTION", "DISCOVERY", "TECHNOLOGY", "INNOVATION", "ENGINEERING", "ROBOTICS", "CYBERNETICS", "NANOTECHNOLOGY",
    "ARCHAEOLOGY", "GEOLOGY", "BIOLOGY", "CHEMISTRY", "PHYSICS", "ASTRONOMY", "METEOROLOGY", "GENETICS"
]


# --- Game States ---
class GameState:
    MENU = 0
    PLAYING = 1
    PAUSED = 2
    GAME_OVER = 3

# --- Particle System for Visual Effects ---
class Particle:
    """A particle for visual effects, like the explosion when a word is found."""
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.size = random.randint(2, 5)
        # Increased particle speed for a more explosive effect
        self.vx = random.uniform(-8, 8)
        self.vy = random.uniform(-8, 8)
        self.lifespan = 255
        
    def update(self):
        """Updates the particle's position and fades it out."""
        self.x += self.vx
        self.y += self.vy
        # Faster fade out for particles
        self.lifespan -= 20
        self.size -= 0.2
        self.vx *= 0.95
        self.vy *= 0.95

    def draw(self, screen):
        """Draws the particle to the screen if it's still alive."""
        if self.lifespan > 0 and self.size > 0:
            surf = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
            pygame.draw.circle(surf, (*self.color, self.lifespan), (self.size, self.size), int(self.size))
            screen.blit(surf, (self.x - self.size, self.y - self.size))

# --- Animated Menu "Particle" for menu screen ---
class MenuLetter:
    """An animated letter used for the main menu screen background."""
    def __init__(self, letter, font):
        self.letter = letter
        self.font = font
        self.x = random.uniform(0, SCREEN_WIDTH)
        self.y = random.uniform(0, SCREEN_HEIGHT)
        # Increased speed and rotation for the menu letters
        self.vx = random.uniform(-4, 4)
        self.vy = random.uniform(-4, 4)
        self.alpha = 255
        self.rotation = 0
        self.rotation_speed = random.uniform(-5, 5)
        self.scale = random.uniform(0.5, 1.5)
        self.color = (random.randint(150, 255), random.randint(150, 255), random.randint(200, 255))
        
    def update(self):
        """Updates the letter's position and rotation."""
        self.x += self.vx
        self.y += self.vy
        self.rotation += self.rotation_speed
        
        # Wrap around the screen
        if self.x < -100: self.x = SCREEN_WIDTH + 100
        if self.x > SCREEN_WIDTH + 100: self.x = -100
        if self.y < -100: self.y = SCREEN_HEIGHT + 100
        if self.y > SCREEN_HEIGHT + 100: self.y = -100

    def draw(self, screen):
        """Draws the letter to the screen."""
        text_surf = self.font.render(self.letter, True, self.color)
        scaled_surf = pygame.transform.scale(text_surf, (int(text_surf.get_width() * self.scale), int(text_surf.get_height() * self.scale)))
        rotated_surf = pygame.transform.rotate(scaled_surf, self.rotation)
        
        surf_with_alpha = pygame.Surface(rotated_surf.get_size(), pygame.SRCALPHA)
        surf_with_alpha.blit(rotated_surf, (0, 0))
        
        # Apply transparency
        alpha_surf = pygame.Surface(surf_with_alpha.get_size(), pygame.SRCALPHA)
        alpha_surf.fill((255, 255, 255, 100))
        surf_with_alpha.blit(alpha_surf, (0,0), special_flags=pygame.BLEND_RGBA_MULT)
        
        screen.blit(surf_with_alpha, (self.x - rotated_surf.get_width() // 2, self.y - rotated_surf.get_height() // 2))

# --- Main Game Class ---
class WordSearchGame:
    """The main class that manages the game state, logic, and rendering."""
    def __init__(self):
        self.game_state = GameState.MENU
        self.high_score = 0
        self.level = 1
        self.score = 0
        self.time_left = LEVEL_TIME
        self.is_paused = False
        
        self.words_to_find = []
        self.found_words = []
        self.grid = [['' for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.selection_start = None
        self.selection_end = None
        self.placements = {}
        
        self.show_message = False
        self.message_text = ""
        self.message_end_time = None
        
        self.hinted_words = []
        self.hint_letters = {}
        self.hint_button_hover = False
        self.particles = []
        self.hints_remaining = INITIAL_HINTS
        self.start_button_rect = None
        self.quit_button_rect = None
        self.start_button_hover = False
        self.quit_button_hover = False
        self.pause_play_button_hover = False
        self.restart_button_hover = False
        self.exit_button_hover = False  # New hover state for the exit button
        self.running = True
        
        self.menu_letters = []
        
        self.last_hint_time = 0
        self.hint_cooldown = 2000 # 2 seconds

        # Player history and high score logic
        self.game_history = self.load_history()
        if self.game_history:
            self.high_score = max(entry['score'] for entry in self.game_history)

    def load_history(self):
        """Loads game history from a JSON file."""
        try:
            with open(HISTORY_FILE, 'r') as f:
                history = json.load(f)
                # Sort by score in descending order
                return sorted(history, key=lambda x: x['score'], reverse=True)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def save_history(self, score, level):
        """Saves a new game session to the history file."""
        new_entry = {
            'score': score,
            'level': level,
            'date': time.strftime("%Y-%m-%d %H:%M:%S")
        }
        
        self.game_history.insert(0, new_entry)
        # Keep only the most recent entries
        self.game_history = self.game_history[:MAX_HISTORY_ENTRIES]
        
        try:
            with open(HISTORY_FILE, 'w') as f:
                json.dump(self.game_history, f, indent=4)
        except IOError:
            print("Warning: Could not save game history to file.")

    def start_new_game(self):
        """Initializes a new game from the first level."""
        self.game_state = GameState.PLAYING
        self.level = 1
        self.score = 0
        self.is_paused = False
        self.reset_level()
        # Fade out menu music and start game music
        pygame.mixer.music.fadeout(1000)
        pygame.mixer.music.load(GAME_MUSIC_FILE)
        pygame.mixer.music.play(-1, 0, 1000)
        
    def reset_game(self):
        """Completely restarts the game from the beginning."""
        self.game_state = GameState.MENU
        self.level = 1
        self.score = 0
        self.is_paused = False
        self.words_to_find = []
        self.found_words = []
        self.grid = [['' for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.selection_start = None
        self.selection_end = None
        self.placements = {}
        self.show_message = False
        self.message_text = ""
        self.message_end_time = None
        self.hinted_words = []
        self.hint_letters = {}
        self.hints_remaining = INITIAL_HINTS
        pygame.time.set_timer(TIMER_EVENT, 0)
        # Load the music for the menu
        pygame.mixer.music.load(MENU_MUSIC_FILE)
        pygame.mixer.music.play(-1, 0, 1000)
        
    def restart_current_game(self):
        """Restarts the current game session without going to the menu."""
        self.game_state = GameState.PLAYING
        self.score = 0
        self.is_paused = False
        self.reset_level()
        # Fade out and restart game music
        pygame.mixer.music.fadeout(1000)
        pygame.mixer.music.load(GAME_MUSIC_FILE)
        pygame.mixer.music.play(-1, 0, 1000)
            
    def reset_level(self):
        """Resets the game for the current level."""
        if self.level <= MAX_LEVELS:
            self.words_to_find = self.get_words_for_level()
            self.found_words = []
            self.hinted_words = []
            self.hint_letters = {}
            self.grid = [['' for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
            self.placements = {}
            self.selection_start = None
            self.selection_end = None
            self.place_words()
            self.fill_empty_cells()
            self.show_message = True
            self.message_text = f"Level {self.level} Unlocked!"
            self.message_end_time = pygame.time.get_ticks() + 3000  # Show for 3 seconds
            self.hints_remaining = INITIAL_HINTS
            self.time_left = LEVEL_TIME
            pygame.time.set_timer(TIMER_EVENT, 1000)
            self.is_paused = False
        else:
            self.game_state = GameState.GAME_OVER
            self.show_message = True
            self.message_text = "You've Completed all 50 Levels!"
            self.message_end_time = pygame.time.get_ticks() + 3000
            self.words_to_find = self.get_words_for_level()
            self.score = 0
            pygame.mixer.music.stop()

    def next_level(self):
        """Advances to the next level."""
        self.level += 1
        self.reset_level()
            
    def get_words_for_level(self):
        """Provides a random list of words from the master list."""
        return random.sample(MASTER_WORD_LIST, k=10)

    def place_words(self):
        """Places words into the grid with different directions."""
        sorted_words = sorted(self.words_to_find, key=len, reverse=True)
        
        for word in sorted_words:
            placed = False
            attempts = 0
            while not placed and attempts < 100:
                attempts += 1
                direction = random.randint(0, 7)
                x = random.randint(0, GRID_SIZE - 1)
                y = random.randint(0, GRID_SIZE - 1)

                if self.can_place(word, x, y, direction):
                    self.placements[word] = self.place(word, x, y, direction)
                    placed = True
    
    def can_place(self, word, x, y, direction):
        """Checks if a word can be placed at a given position and direction."""
        dx, dy = self.get_direction_vector(direction)
        for i, letter in enumerate(word):
            nx, ny = x + i * dx, y + i * dy
            if not (0 <= nx < GRID_SIZE and 0 <= ny < GRID_SIZE):
                return False
            if self.grid[ny][nx] != '' and self.grid[ny][nx] != letter:
                return False
        return True

    def place(self, word, x, y, direction):
        """Places a word into the grid and returns its coordinates."""
        dx, dy = self.get_direction_vector(direction)
        coords = []
        for i, letter in enumerate(word):
            nx, ny = x + i * dx, y + i * dy
            self.grid[ny][nx] = letter
            coords.append((nx, ny))
        return coords

    def get_direction_vector(self, direction):
        """Returns the (dx, dy) vector for a given direction."""
        vectors = [
            (1, 0), (1, 1), (0, 1), (-1, 1),
            (-1, 0), (-1, -1), (0, -1), (1, -1)
        ]
        return vectors[direction]

    def fill_empty_cells(self):
        """Fills remaining empty cells with random letters."""
        for y in range(GRID_SIZE):
            for x in range(GRID_SIZE):
                if self.grid[y][x] == '':
                    self.grid[y][x] = random.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ')

    def get_selected_word(self, start_pos, end_pos):
        """Extracts the word from the grid based on the selection."""
        start_x, start_y = start_pos
        end_x, end_y = end_pos
        
        if not (start_x == end_x or start_y == end_y or abs(start_x - end_x) == abs(start_y - end_y)):
            return ""

        dx = 0 if start_x == end_x else (1 if end_x > start_x else -1)
        dy = 0 if start_y == end_y else (1 if end_y > start_y else -1)

        word = ""
        x, y = start_x, start_y
        while True:
            word += self.grid[y][x]
            if x == end_x and y == end_y:
                break
            x += dx
            y += dy
        
        return word

    def check_selection(self):
        """Checks if the selected word is a valid word to be found."""
        if not self.selection_start or not self.selection_end:
            return

        word = self.get_selected_word(self.selection_start, self.selection_end)
        
        found_a_word = False
        points = 0
        
        if word in self.words_to_find and word not in self.found_words:
            self.found_words.append(word)
            found_a_word = True
            points = len(word) * 10
        
        reversed_word = word[::-1]
        if reversed_word in self.words_to_find and reversed_word not in self.found_words:
            self.found_words.append(reversed_word)
            found_a_word = True
            points = len(reversed_word) * 10

        if found_a_word:
            self.score += points
            
            words_to_remove_hint = []
            if word in self.words_to_find:
                words_to_remove_hint.append(word)
            if reversed_word in self.words_to_find:
                words_to_remove_hint.append(reversed_word)
            
            for w in words_to_remove_hint:
                if w in self.hint_letters:
                    del self.hint_letters[w]
                if w in self.hinted_words:
                    self.hinted_words.remove(w)
            self.generate_particles()
        
        self.selection_start = None
        self.selection_end = None
    
        if len(self.found_words) == len(self.words_to_find):
            if self.score > self.high_score:
                self.high_score = self.score
            self.show_message = True
            self.message_text = f"Level {self.level} Complete!"
            self.message_end_time = pygame.time.get_ticks() + 3000
            pygame.time.set_timer(TIMER_EVENT, 0)
            self.is_paused = True
            pygame.mixer.music.pause()
            
    def generate_particles(self):
        """Creates an explosion of particles at the selection points."""
        if not self.selection_start or not self.selection_end:
            return
            
        start_x, start_y = self.selection_start
        end_x, end_y = self.selection_end
        
        start_rect = pygame.Rect(
            GRID_X_OFFSET + start_x * CELL_SIZE,
            GRID_Y_OFFSET + start_y * CELL_SIZE,
            CELL_SIZE, CELL_SIZE
        )
        
        end_rect = pygame.Rect(
            GRID_X_OFFSET + end_x * CELL_SIZE,
            GRID_Y_OFFSET + end_y * CELL_SIZE,
            CELL_SIZE, CELL_SIZE
        )

        for _ in range(100):
            self.particles.append(Particle(start_rect.centerx, start_rect.centery, FOUND_COLOR))
            self.particles.append(Particle(end_rect.centerx, end_rect.centery, FOUND_COLOR))
            
    def give_hint(self):
        """Provides a hint by highlighting a random letter of an unfound word."""
        if self.hints_remaining <= 0:
            self.show_message = True
            self.message_text = "No more hints for this level!"
            self.message_end_time = pygame.time.get_ticks() + 3000
            return
        
        if pygame.time.get_ticks() - self.last_hint_time < self.hint_cooldown:
            return

        unfound_words = [word for word in self.words_to_find if word not in self.found_words and word[::-1] not in self.found_words and word not in self.hinted_words]
        
        if unfound_words:
            hint_word = random.choice(unfound_words)
            self.hinted_words.append(hint_word)

            coords = self.placements.get(hint_word)
            if not coords:
                coords = self.placements.get(hint_word[::-1])
            
            if coords:
                hint_coord = random.choice(coords)
                self.hint_letters[hint_word] = hint_coord
                self.show_message = True
                self.message_text = f"Hint given for a letter in '{hint_word}'!"
                self.message_end_time = pygame.time.get_ticks() + 3000
                self.hints_remaining -= 1
                self.last_hint_time = pygame.time.get_ticks()
        else:
            self.show_message = True
            self.message_text = "No more words to hint!"
            self.message_end_time = pygame.time.get_ticks() + 3000
            
    # --- Input Handlers ---
    def handle_mouse_down(self, pos):
        """Handles mouse click events."""
        if self.game_state == GameState.MENU:
            if self.start_button_rect and self.start_button_rect.collidepoint(pos):
                self.start_new_game()
            elif self.quit_button_rect and self.quit_button_rect.collidepoint(pos):
                self.running = False
        elif self.game_state == GameState.PLAYING or self.game_state == GameState.PAUSED:
            if PAUSE_PLAY_BUTTON_RECT and PAUSE_PLAY_BUTTON_RECT.collidepoint(pos):
                self.is_paused = not self.is_paused
                if self.is_paused:
                    pygame.time.set_timer(TIMER_EVENT, 0)
                    pygame.mixer.music.pause()
                else:
                    pygame.time.set_timer(TIMER_EVENT, 1000)
                    pygame.mixer.music.unpause()
            elif RESTART_BUTTON_RECT and RESTART_BUTTON_RECT.collidepoint(pos):
                self.restart_current_game()
            elif EXIT_BUTTON_RECT and EXIT_BUTTON_RECT.collidepoint(pos): # New exit button logic
                self.running = False
            elif self.game_state == GameState.PLAYING:
                if HINT_BUTTON_RECT and HINT_BUTTON_RECT.collidepoint(pos):
                    self.give_hint()
                else:
                    cell_x, cell_y = self.get_cell_from_pos(pos)
                    if 0 <= cell_x < GRID_SIZE and 0 <= cell_y < GRID_SIZE:
                        self.selection_start = (cell_x, cell_y)
            
    def handle_mouse_motion(self, pos):
        """Handles mouse movement for hover effects and selection."""
        if self.game_state == GameState.MENU:
            if self.start_button_rect:
                self.start_button_hover = self.start_button_rect.collidepoint(pos)
            if self.quit_button_rect:
                self.quit_button_hover = self.quit_button_rect.collidepoint(pos)
        elif self.game_state == GameState.PLAYING or self.game_state == GameState.PAUSED:
            self.pause_play_button_hover = PAUSE_PLAY_BUTTON_RECT and PAUSE_PLAY_BUTTON_RECT.collidepoint(pos)
            self.restart_button_hover = RESTART_BUTTON_RECT and RESTART_BUTTON_RECT.collidepoint(pos)
            self.exit_button_hover = EXIT_BUTTON_RECT and EXIT_BUTTON_RECT.collidepoint(pos) # New exit button hover
            self.hint_button_hover = HINT_BUTTON_RECT and HINT_BUTTON_RECT.collidepoint(pos)
            
            if self.game_state == GameState.PLAYING:
                if self.selection_start:
                    cell_x, cell_y = self.get_cell_from_pos(pos)
                    if 0 <= cell_x < GRID_SIZE and 0 <= cell_y < GRID_SIZE:
                        self.selection_end = (cell_x, cell_y)
    
    def handle_mouse_up(self, pos):
        """Handles mouse button release, completing a selection."""
        if self.game_state == GameState.PLAYING and self.selection_start:
            cell_x, cell_y = self.get_cell_from_pos(pos)
            if 0 <= cell_x < GRID_SIZE and 0 <= cell_y < GRID_SIZE:
                self.selection_end = (cell_x, cell_y)
                self.check_selection()
            self.selection_start = None
            self.selection_end = None
            
    def get_cell_from_pos(self, pos):
        """Converts mouse coordinates to grid coordinates."""
        mouse_x, mouse_y = pos
        cell_x = (mouse_x - GRID_X_OFFSET) // CELL_SIZE
        cell_y = (mouse_y - GRID_Y_OFFSET) // CELL_SIZE
        return cell_x, cell_y

    # --- Drawing Functions ---
    def draw(self, screen, title_font, grid_font, word_list_font):
        """Main drawing function, handles different game states."""
        screen.fill(BG_COLOR)
        
        if self.game_state == GameState.MENU:
            self.draw_menu(screen, title_font, word_list_font)
        elif self.game_state == GameState.PLAYING or self.game_state == GameState.PAUSED:
            self.draw_game_elements(screen, title_font, grid_font, word_list_font)
            if self.is_paused:
                self.draw_paused_overlay(screen, title_font)

        # Check if a timed message should be shown
        if self.show_message and self.message_end_time and pygame.time.get_ticks() < self.message_end_time:
            self.draw_message_box(screen, pygame.font.Font(None, 48))
        else:
            self.show_message = False

        pygame.display.flip()
        
    def draw_menu(self, screen, title_font, word_list_font):
        """Draws the main menu screen with animation and game history."""
        # Update and draw animated letters
        for letter in self.menu_letters:
            letter.update()
            letter.draw(screen)

        # Draw the main title
        title_text = title_font.render("Pygame Word Search", True, TEXT_COLOR)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 150))
        screen.blit(title_text, title_rect)

        # Draw the high score
        high_score_text = word_list_font.render(f"High Score: {self.high_score}", True, SCORE_COLOR)
        high_score_rect = high_score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 80))
        screen.blit(high_score_text, high_score_rect)

        # Draw menu buttons
        button_width, button_height = 200, 60
        start_button_rect = pygame.Rect(
            (SCREEN_WIDTH - button_width) // 2,
            SCREEN_HEIGHT // 2,
            button_width, button_height
        )
        quit_button_rect = pygame.Rect(
            (SCREEN_WIDTH - button_width) // 2,
            SCREEN_HEIGHT // 2 + button_height + 20,
            button_width, button_height
        )
        
        # Start button
        button_color = BUTTON_HOVER_COLOR if self.start_button_hover else BUTTON_COLOR
        pygame.draw.rect(screen, button_color, start_button_rect, border_radius=10)
        start_text = word_list_font.render("Start Game", True, TEXT_COLOR)
        start_rect = start_text.get_rect(center=start_button_rect.center)
        screen.blit(start_text, start_rect)

        # Quit button
        button_color = BUTTON_HOVER_COLOR if self.quit_button_hover else BUTTON_COLOR
        pygame.draw.rect(screen, button_color, quit_button_rect, border_radius=10)
        quit_text = word_list_font.render("Quit", True, TEXT_COLOR)
        quit_rect = quit_text.get_rect(center=quit_button_rect.center)
        screen.blit(quit_text, quit_rect)
        
        self.start_button_rect = start_button_rect
        self.quit_button_rect = quit_button_rect

        # Draw game history
        history_title = word_list_font.render("Recent Scores:", True, WORD_LIST_COLOR)
        screen.blit(history_title, (20, 20))
        for i, entry in enumerate(self.game_history):
            history_text = word_list_font.render(f"Score: {entry['score']} | Level: {entry['level']}", True, WORD_LIST_COLOR)
            screen.blit(history_text, (20, 50 + i * 35))

    def draw_game_elements(self, screen, title_font, grid_font, word_list_font):
        """Draws the main game screen with the grid, word list, and UI elements."""
        # Main title and score
        title_text = title_font.render("Pygame Word Search", True, TEXT_COLOR)
        level_text = word_list_font.render(f"Level: {self.level}/{MAX_LEVELS}", True, WORD_LIST_COLOR)
        score_text = word_list_font.render(f"Score: {self.score}", True, SCORE_COLOR)
        
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 50))
        level_rect = level_text.get_rect(center=(SCREEN_WIDTH // 2, 90))
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 130))
        
        screen.blit(title_text, title_rect)
        screen.blit(level_text, level_rect)
        screen.blit(score_text, score_rect)

        # Draw the grid with drop shadow
        for y in range(GRID_SIZE):
            for x in range(GRID_SIZE):
                rect = pygame.Rect(GRID_X_OFFSET + x * CELL_SIZE, GRID_Y_OFFSET + y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                
                shadow_rect = pygame.Rect(rect.x + 3, rect.y + 3, rect.width, rect.height)
                pygame.draw.rect(screen, (0, 0, 0, 50), shadow_rect, border_radius=5)
                
                pygame.draw.rect(screen, GRID_BG_COLOR, rect, border_radius=5)
                pygame.draw.rect(screen, GRID_LINE_COLOR, rect, 1, border_radius=5)
                
                letter = self.grid[y][x]
                text_surface = grid_font.render(letter, True, TEXT_COLOR)
                text_rect = text_surface.get_rect(center=rect.center)
                screen.blit(text_surface, text_rect)
        
        # Draw current selection and found words
        if self.selection_start and self.selection_end:
            self.draw_selection(screen)

        for word in self.found_words:
            color = FOUND_COLOR
            if word in self.placements:
                self.draw_found_word(screen, self.placements[word], color)
            elif word[::-1] in self.placements:
                self.draw_found_word(screen, self.placements[word[::-1]], color)

        # Draw hints with a more dynamic pulsing effect
        current_time = pygame.time.get_ticks()
        for word, coord in self.hint_letters.items():
            x, y = coord
            rect = pygame.Rect(GRID_X_OFFSET + x * CELL_SIZE, GRID_Y_OFFSET + y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            
            # Increased pulse speed and intensity for a more lively effect
            pulse_size = 5 + 8 * math.sin(current_time / 100)
            circle_center = rect.center
            circle_radius = CELL_SIZE // 2 - 10
            pygame.draw.circle(screen, HINT_COLOR, circle_center, int(circle_radius * (1 + pulse_size/20)), int(pulse_size))

            letter = self.grid[y][x]
            text_surface = grid_font.render(letter, True, HINT_COLOR)
            text_rect = text_surface.get_rect(center=rect.center)
            screen.blit(text_surface, text_rect)

        # Draw particles
        for p in self.particles:
            p.update()
            p.draw(screen)

        self.particles = [p for p in self.particles if p.lifespan > 0]

        # Draw word list
        word_list_title = word_list_font.render("Words to Find:", True, TEXT_COLOR)
        screen.blit(word_list_title, (WORD_LIST_X_OFFSET, WORD_LIST_Y_OFFSET - WORD_LIST_SPACING))

        for i, word in enumerate(self.words_to_find):
            color = WORD_LIST_COLOR if word in self.found_words else TEXT_COLOR
            text_surface = word_list_font.render(word.upper(), True, color)
            
            if word in self.found_words:
                text_rect = text_surface.get_rect(topleft=(WORD_LIST_X_OFFSET, WORD_LIST_Y_OFFSET + i * WORD_LIST_SPACING))
                pygame.draw.line(screen, STRIKETHROUGH_COLOR, text_rect.topleft, text_rect.bottomright, 2)
            
            screen.blit(text_surface, (WORD_LIST_X_OFFSET, WORD_LIST_Y_OFFSET + i * WORD_LIST_SPACING))
            
        # Draw UI Buttons
        self.draw_ui_buttons(screen, word_list_font)
        
    def draw_ui_buttons(self, screen, font):
        """Draws the pause/play, restart, and hint buttons in a clean layout."""
        global PAUSE_PLAY_BUTTON_RECT, RESTART_BUTTON_RECT, HINT_BUTTON_RECT, TIMER_TEXT_RECT, EXIT_BUTTON_RECT

        # --- Left-aligned UI ---
        # Pause/Play button
        pause_play_color = BUTTON_HOVER_COLOR if self.pause_play_button_hover else BUTTON_COLOR
        PAUSE_PLAY_BUTTON_RECT = pygame.Rect(20, 20, BUTTON_SIZE[0], BUTTON_SIZE[1])
        pygame.draw.rect(screen, pause_play_color, PAUSE_PLAY_BUTTON_RECT, border_radius=10)
        
        button_text = "Play" if self.is_paused else "Pause"
        text_surface = font.render(button_text, True, TEXT_COLOR)
        text_rect = text_surface.get_rect(center=PAUSE_PLAY_BUTTON_RECT.center)
        screen.blit(text_surface, text_rect)
        
        # Restart button
        restart_color = BUTTON_HOVER_COLOR if self.restart_button_hover else BUTTON_COLOR
        RESTART_BUTTON_RECT = pygame.Rect(20, 20 + BUTTON_SIZE[1] + 10, BUTTON_SIZE[0], BUTTON_SIZE[1])
        pygame.draw.rect(screen, restart_color, RESTART_BUTTON_RECT, border_radius=10)
        
        restart_text = font.render("Restart", True, TEXT_COLOR)
        restart_rect = restart_text.get_rect(center=RESTART_BUTTON_RECT.center)
        screen.blit(restart_text, restart_rect)

        # Exit button
        exit_color = BUTTON_HOVER_COLOR if self.exit_button_hover else BUTTON_COLOR
        EXIT_BUTTON_RECT = pygame.Rect(20, RESTART_BUTTON_RECT.bottom + 10, EXIT_BUTTON_SIZE[0], EXIT_BUTTON_SIZE[1])
        pygame.draw.rect(screen, exit_color, EXIT_BUTTON_RECT, border_radius=10)

        exit_text = font.render("Exit", True, TEXT_COLOR)
        exit_rect = exit_text.get_rect(center=EXIT_BUTTON_RECT.center)
        screen.blit(exit_text, exit_rect)


        # --- Right-aligned UI ---
        # Timer display
        timer_text = font.render(f"Time: {self.time_left}", True, TIMER_COLOR)
        TIMER_TEXT_RECT = timer_text.get_rect(topright=(SCREEN_WIDTH - 20, 20))
        screen.blit(timer_text, TIMER_TEXT_RECT)

        # Hint count text (new position)
        hint_count_text = font.render(f"Hints: {self.hints_remaining}", True, HINT_COLOR)
        hint_count_rect = hint_count_text.get_rect(topright=(SCREEN_WIDTH - 20, 20 + 50))
        screen.blit(hint_count_text, hint_count_rect)

        # Hint button (new position)
        button_color = HINT_BUTTON_HOVER_COLOR if self.hint_button_hover and self.hints_remaining > 0 and not self.is_paused else BUTTON_COLOR
        if self.hints_remaining <= 0 or self.is_paused:
            button_color = (80, 80, 80)
        
        HINT_BUTTON_RECT = pygame.Rect(
            SCREEN_WIDTH - HINT_BUTTON_SIZE[0] - 20, hint_count_rect.bottom + 10,
            HINT_BUTTON_SIZE[0], HINT_BUTTON_SIZE[1]
        )
        pygame.draw.rect(screen, button_color, HINT_BUTTON_RECT, border_radius=10)
        
        hint_icon_text = font.render("💡", True, HINT_COLOR)
        hint_icon_rect = hint_icon_text.get_rect(center=HINT_BUTTON_RECT.center)
        screen.blit(hint_icon_text, hint_icon_rect)
        
    def draw_paused_overlay(self, screen, title_font):
        """Draws an overlay when the game is paused."""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        screen.blit(overlay, (0,0))

        paused_text = title_font.render("PAUSED", True, TEXT_COLOR)
        paused_rect = paused_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        screen.blit(paused_text, paused_rect)
        
    def draw_game_over_and_exit(self, screen, title_font, word_list_font):
        """Draws the game over screen, saves history, and exits."""
        # Save game history
        self.save_history(self.score, self.level)

        # Draw game over screen for a brief moment
        game_over_text = title_font.render("Game Over!", True, STRIKETHROUGH_COLOR)
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 100))
        screen.blit(game_over_text, game_over_rect)

        score_text = word_list_font.render(f"Final Score: {self.score}", True, SCORE_COLOR)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        screen.blit(score_text, score_rect)

        high_score_text = word_list_font.render(f"High Score: {self.high_score}", True, SCORE_COLOR)
        high_score_rect = high_score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        screen.blit(high_score_text, high_score_rect)
        pygame.display.flip()
        
        # Wait a few seconds before exiting so the user can see the final score
        pygame.time.wait(4000)
        self.running = False

    def draw_message_box(self, screen, font):
        """Draws a message box, used for notifications like 'Level Unlocked!'."""
        box_width, box_height = 600, 150
        box_rect = pygame.Rect(
            (SCREEN_WIDTH - box_width) // 2,
            (SCREEN_HEIGHT - box_height) // 2,
            box_width, box_height
        )
        pygame.draw.rect(screen, MESSAGE_BOX_BG_COLOR, box_rect, border_radius=15)
        pygame.draw.rect(screen, MESSAGE_BOX_BORDER_COLOR, box_rect, 5, border_radius=15)

        message_surface = font.render(self.message_text, True, TEXT_COLOR)
        message_rect = message_surface.get_rect(center=box_rect.center)
        screen.blit(message_surface, message_rect)

    def draw_selection(self, screen):
        """Draws the line for the user's current selection."""
        start_x, start_y = self.selection_start
        end_x, end_y = self.selection_end

        start_rect = pygame.Rect(
            GRID_X_OFFSET + start_x * CELL_SIZE,
            GRID_Y_OFFSET + start_y * CELL_SIZE,
            CELL_SIZE, CELL_SIZE
        )
        end_rect = pygame.Rect(
            GRID_X_OFFSET + end_x * CELL_SIZE,
            GRID_Y_OFFSET + end_y * CELL_SIZE,
            CELL_SIZE, CELL_SIZE
        )

        pygame.draw.line(
            screen,
            SELECTED_COLOR,
            start_rect.center,
            end_rect.center,
            5
        )

    def draw_found_word(self, screen, coords, color):
        """Draws a line over a found word on the grid."""
        start_x, start_y = coords[0]
        end_x, end_y = coords[-1]
        
        start_rect = pygame.Rect(
            GRID_X_OFFSET + start_x * CELL_SIZE,
            GRID_Y_OFFSET + start_y * CELL_SIZE,
            CELL_SIZE, CELL_SIZE
        )
        end_rect = pygame.Rect(
            GRID_X_OFFSET + end_x * CELL_SIZE,
            GRID_Y_OFFSET + end_y * CELL_SIZE,
            CELL_SIZE, CELL_SIZE
        )

        pygame.draw.line(
            screen,
            color,
            start_rect.center,
            end_rect.center,
            5
        )
        
    def run(self):
        """The main game loop."""
        global SCREEN_WIDTH, SCREEN_HEIGHT, GRID_X_OFFSET, GRID_Y_OFFSET, WORD_LIST_X_OFFSET, WORD_LIST_Y_OFFSET
        
        pygame.init()
        pygame.mixer.init()
        
        # This will be used to create the animated menu letters
        menu_font = pygame.font.Font(None, 64)
        for letter in "WORDSEARCH":
            self.menu_letters.append(MenuLetter(letter, menu_font))

        try:
            # This is the line where the main menu music is loaded.
            pygame.mixer.music.load(MENU_MUSIC_FILE)
            pygame.mixer.music.play(-1, 0, 1000) # Play menu music on a loop with a fade-in
        except pygame.error:
            print(f"Warning: Could not load music file '{MENU_MUSIC_FILE}'. Please ensure the file exists.")
        
        screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        
        info = pygame.display.Info()
        SCREEN_WIDTH, SCREEN_HEIGHT = info.current_w, info.current_h
        
        pygame.display.set_caption("Pygame Word Search")
        
        title_font = pygame.font.Font(None, 72)
        grid_font = pygame.font.Font(None, 48)
        word_list_font = pygame.font.Font(None, 36)
        
        button_width, button_height = 200, 60
        self.start_button_rect = pygame.Rect(
            (SCREEN_WIDTH - button_width) // 2,
            SCREEN_HEIGHT // 2,
            button_width, button_height
        )
        self.quit_button_rect = pygame.Rect(
            (SCREEN_WIDTH - button_width) // 2,
            SCREEN_HEIGHT // 2 + button_height + 20,
            button_width, button_height
        )

        grid_width = GRID_SIZE * CELL_SIZE
        word_list_width = 300
        total_width = grid_width + word_list_width + 100
        
        GRID_X_OFFSET = (SCREEN_WIDTH - total_width) // 2
        GRID_Y_OFFSET = (SCREEN_HEIGHT - (GRID_SIZE * CELL_SIZE)) // 2 + 50
        
        WORD_LIST_X_OFFSET = GRID_X_OFFSET + grid_width + 100
        WORD_LIST_Y_OFFSET = (SCREEN_HEIGHT - (10 * WORD_LIST_SPACING)) // 2 + 50
        
        clock = pygame.time.Clock()
        
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.running = False
                    elif event.key == pygame.K_p and self.game_state in [GameState.PLAYING, GameState.PAUSED]:
                        self.is_paused = not self.is_paused
                        if self.is_paused:
                            pygame.time.set_timer(TIMER_EVENT, 0)
                            pygame.mixer.music.pause()
                        else:
                            pygame.time.set_timer(TIMER_EVENT, 1000)
                            pygame.mixer.music.unpause()
                
                if self.game_state in [GameState.PLAYING, GameState.PAUSED]:
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        self.handle_mouse_down(event.pos)
                    elif event.type == pygame.MOUSEMOTION:
                        self.handle_mouse_motion(event.pos)
                    elif event.type == pygame.MOUSEBUTTONUP and not self.is_paused:
                        self.handle_mouse_up(event.pos)
                    elif event.type == TIMER_EVENT and not self.is_paused:
                        self.time_left -= 1
                        if self.time_left <= 0:
                            # Game over logic: Draw, save history, and exit immediately
                            self.draw_game_over_and_exit(screen, title_font, word_list_font)
                elif self.game_state == GameState.MENU:
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        self.handle_mouse_down(event.pos)
                    elif event.type == pygame.MOUSEMOTION:
                        self.handle_mouse_motion(event.pos)

            self.draw(screen, title_font, grid_font, word_list_font)
            
            clock.tick(60)

        pygame.quit()
        sys.exit()

if __name__ == '__main__':
    game = WordSearchGame()
    game.run()
