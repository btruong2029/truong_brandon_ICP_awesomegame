# This file was created by Brandon Truong
# Code inspired by Chris bradfield who was inspired by Notch

# Data types: boolean, JSON, strings,

# Input (events): Keyboard, mouse, right click, voice, power button, eye tracking, camera, gyroscoping,
# electrostatic, location, volume button, microphone, 

# Process: Cursor position, position of the player, score, enemy position, 
# Aim in FPS, 

# Output: Graphics - things are drawn, sound: jump, walking, power up,
# haptics

#GOALS Get more goals than enemy team before time runs out

#RULES Dont touch the ball with your hand

#FEEDBACK when the ball goes into the goal you score

#FREEDOM you can move freely

import pygame as pg #importing as pg to make typing pygame easier
from os import path
from settings import * #imports everything from settings.py
from sprites import * #imports everything from sprites.py
from utils import *

class Game: #initializing class Game
    def __init__(self):
        pg.init() #initializing pygame
        pg.mixer.init() #initializing pygame sound
        self.screen = pg.display.set_mode((WIDTH, HEIGHT)) #setting screen size to 800x600 from settings.py
        print("game initialized...")
        pg.display.set_caption(TITLE) #changing window name to TITLE from settings.py
        self.running = True 
        self.playing = True
        self.clock = pg.time.Clock()
        self.high_score = 0 
        self.score1 = 0
        self.score2 = 0
        self.gametime = 120 #120 for 120 seconds
        self.start_time = pg.time.get_ticks()
        self.game_over = False
        self.time_left = self.gametime
        self.winner = "No one..."
        self.kickoff_end = 0

    def reset_players(self):
        for player in [self.player, self.player2]:
            player.pos = player.spawn_pos.copy()
            player.rect.center = player.pos
            player.hit_rect.center = player.pos
            player.vel = vec(0,0)
            player.acc = vec(0,0)
            player.frozen = False
            self.kickoff_end = pg.time.get_ticks() + 3000 # 3ssecond kickoff

    def load_data(self, map): # Load data responsible for accessing/making images, sounds, and text 
        self.game_dir = path.dirname(__file__)
        self.game_save_file = path.join(self.game_dir, "highscore.txt") 
        self.img_dir = path.join(self.game_dir, 'images')
        # sound tweaking
        self.snd_dir = path.join(self.game_dir, 'audio')
        # imports audio from audio file
        self.pickup_snd = pg.mixer.Sound(path.join(self.snd_dir, "Picked Coin Echo 2.wav")) 
        self.jump_snd = pg.mixer.Sound(path.join(self.snd_dir, "slime_jump.wav")) 
        self.map = Map(path.join(self.game_dir, map))

# checks if save file works
        try:
            with open(self.game_save_file, "x", encoding="utf-8") as file: # "x" opens the file only if it doesnt exist 
                file.write("hello world")
            print("file created successfully!")
        except:
            print("File already exists")

        with open(self.game_save_file, "r") as file: # opens the file and "r"/ reads it
            try:
                self.high_score = int(file.read())
            except:
                print("high score not read")

    def new(self): #instantiates sprites
        self.load_data('level1.txt')
        self.all_sprites = pg.sprite.Group()
        self.all_walls = pg.sprite.Group()
        self.all_mobs = pg.sprite.Group()
        self.all_coins = pg.sprite.Group()
        self.all_particles = pg.sprite.Group()
        self.all_balls = pg.sprite.Group()
        self.all_goalboxes = pg.sprite.Group()
        self.all_snowballs = pg.sprite.Group()


 # adds the classes to the game, or where all of them get instantiated into the game
        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                if tile == "1":
                    Wall(self, col, row)
                if tile == 'M':
                    Mob(self,col,row)
        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                if tile == "P":
                    self.player = Player(self, col, row)
        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                if tile == "C":
                    Coin(self, col, row)
        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                if tile == "S":
                    Soccerball(self, col, row)        
        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                if tile == "G":
                    Goalbox(self, col, row)        
        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                if tile == "2":
                    self.player2 = PlayerTwo(self, col, row)             
        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                if tile == "L":
                    Goalbox2(self, col, row)  
        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                if tile == "L":
                    Goalbox2(self, col, row) 

        # adds looping audio                    
        pg.mixer.music.load(path.join(self.snd_dir, "Intro Theme.mp3"))
        pg.mixer.music.play(loops=-1)                

    def run(self):
        self.playing = True
        while self.playing: #will always be True until user exits game where self.running will become False
            self.dt = self.clock.tick(FPS) / 1000
            self.events() #when user launches game, self.running will be True, so it will run the events method
            #self.update()
            self.draw() #draws the background color
            self.update() #updates the movement of the white block
    def events(self):
        for event in pg.event.get():
            if event.type == pg.QUIT: #changes the self.running to False to quit the game when the X button is clicked to close the window and quit the while loop in the run method
                if self.score > self.high_score:
                    with open(path.join(self.game_dir, self.game_save_file), "w") as f: #check if the current game score is the same or less, if it isnt then it overwrites
                        f.write(str(self.score))
                if self.playing:
                    self.playing = False
                self.running = False
    def draw(self):
        #last things are drawn on top and first things are on the bottom
        self.screen.fill(BGCOLOR) #tells the code which color to fill the background
        self.all_sprites.draw(self.screen) #everything will be drawn on the screen
        # adds fps text and coin collection text
        self.draw_text("Time:" + str(int(self.time_left)), 24, WHITE, WIDTH/2, HEIGHT/4) 
        # self.draw_text(f"Coins:{self.player.coins}", 24, WHITE, WIDTH/2, HEIGHT/7)
        # self.draw_text("High score: " + str(self.high_score), 24, WHITE, WIDTH/2, HEIGHT/12)
        self.draw_text(str(self.score1), 96, WHITE, WIDTH/2 - 60, HEIGHT/9.5)
        self.draw_text(":", 96, WHITE, WIDTH/2, HEIGHT/9.5)
        self.draw_text(str(self.score2), 96, WHITE, WIDTH/2 + 60, HEIGHT/9.5)
        self.draw_text("WAD to move", 24, WHITE, WIDTH/11.5, HEIGHT/20)
        self.draw_text("E to shoot, Hold the E key to increase power", 24, WHITE, WIDTH / 5, HEIGHT/8)
        self.draw_text("Press S to throw a snowball", 24, WHITE, WIDTH/7.5, HEIGHT/11 )
        self.draw_text("Press Q to steal", 24, WHITE, WIDTH/10, HEIGHT/6)
        self.draw_text("IJL to move", 24, WHITE, WIDTH - 170, HEIGHT/20)
        self.draw_text("U to shoot, Hold the U key to increase power", 24, WHITE, WIDTH - 280, HEIGHT/8)
        self.draw_text("Press K to throw a snowball", 24, WHITE, WIDTH - 200, HEIGHT/11)
        self.draw_text("Press O to steal", 24, WHITE, WIDTH - 150, HEIGHT/6)

        if pg.time.get_ticks() < self.kickoff_end:
            remaining_time = (self.kickoff_end - pg.time.get_ticks()) // 1000 + 1 #divided by 1000 bc get ticks uses miliseconds
            countdown = self.draw_text(str(remaining_time), 100, WHITE, WIDTH // 2, HEIGHT // 2)
            self.draw_text(countdown, 48, WHITE, WIDTH/2, HEIGHT/6.5)
        pg.display.flip()

    def draw_text(self,text,size,color,x,y): 
        font_name = pg.font.match_font('georgia')
        font = pg.font.Font(font_name, size)
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        text_rect.midtop = (x,y)
        self.screen.blit(text_surface, text_rect)

    def update(self):
        if not self.game_over: #i use not because gameover is preset to false
            self.all_sprites.update()
            now = (pg.time.get_ticks() - self.start_time) / 1000
            self.time_left = self.gametime - now
            if self.time_left <= 0:
                self.time_left = 0
                self.game_over = True
                self.playing = False

if __name__ == "__main__": #checks if we are in main.py and if we are in main.py, it will initialize Game
    g = Game()
 
while g.running: #keeps the window open forever
    g.new()
    g.run()
    if g.score1 > g.score2:
        print("Player 2 WINS !!!")
        g.winner = "Player 2"
    if g.score2 > g.score1:
        print("Player 1 WINS !!!")
        g.winner = "Player 1"
    else:
        print("Its a tie :(")