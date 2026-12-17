import pygame as pg
from settings import *
from pygame.sprite import Sprite
from utils import *
from random import randint
from os import path
import random
import time

vec = pg.math.Vector2

#This block of code creates collisions for the player, mob, and walls
def collide_hit_rect(one, two):
    return one.hit_rect.colliderect(two.rect)

#This block of code creates collisions for player to player
def collide_hit_rect_players(one, two):
    return one.hit_rect.colliderect(two.hit_rect)

def collide_with_walls(sprite, group, dir):
    # check for x collision
    if dir == 'x':
        # checking to see if we've collided with hitrects
        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
        if hits:
            # this line checks to see if we're to the left of the wall
            if hits[0].rect.centerx > sprite.hit_rect.centerx:
                # reposition the player (sprite) to the left side of the wall
                sprite.pos.x = hits[0].rect.left - sprite.hit_rect.width / 2
            if hits[0].rect.centerx < sprite.hit_rect.centerx:
                sprite.pos.x = hits[0].rect.right + sprite.hit_rect.width / 2 
            sprite.vel.x = 0
            sprite.hit_rect.centerx = sprite.pos.x
            return True
    if dir == 'y':
        # checking to see if we've collided with hitrects
        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
        if hits:
            # this line checks to see if we're above the wall
            if hits[0].rect.centery > sprite.hit_rect.centery:
                # reposition the player (sprite) to the top of the wall
                sprite.pos.y = hits[0].rect.top - sprite.hit_rect.height / 2
            if hits[0].rect.centery < sprite.hit_rect.centery:
                sprite.pos.y = hits[0].rect.bottom + sprite.hit_rect.height / 2 
            sprite.vel.y = 0
            sprite.hit_rect.centery = sprite.pos.y
            return True
    return False

# this is the same code as with walls, but checks for player to player collision
def collide_with_players(player, player2, dir):
    group = pg.sprite.Group(player2) # i turned player2, or i guess another player into a group in order for spritecollide to work because it only works between a sprite and spritegroup
    # check for x collision
    if dir == 'x':
        # checking to see if we've collided with hitrects
        hits = pg.sprite.spritecollide(player, group, False, collide_hit_rect_players)
        if hits:
            # this line checks to see if we're to the left of the wall
            if hits[0].rect.centerx > player.hit_rect.centerx:
                # reposition the player (sprite) to the left side of the wall
                player.pos.x = hits[0].rect.left - player.hit_rect.width / 2
            if hits[0].rect.centerx < player.hit_rect.centerx:
                player.pos.x = hits[0].rect.right + player.hit_rect.width / 2 
            player.vel.x = 0
            player.hit_rect.centerx = player.pos.x
            return True
    if dir == 'y':
        # checking to see if we've collided with hitrects
        hits = pg.sprite.spritecollide(player, group, False, collide_hit_rect_players)
        if hits:
            # this line checks to see if we're above the wall
            if hits[0].rect.centery > player.hit_rect.centery:
                # reposition the player (sprite) to the top of the wall
                player.pos.y = hits[0].rect.top - player.hit_rect.height / 2
            if hits[0].rect.centery < player.hit_rect.centery:
                player.pos.y = hits[0].rect.bottom + player.hit_rect.height / 2 
            player.vel.y = 0
            player.hit_rect.centery = player.pos.y
            return True
    return False


#creates player class, and all of it's attributes. ex: position, color, etc..., all of the classes like walls and mobs follow basically the same principles of the player, all of them have collision and similar instantiation
class Player(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "spritesheet.png")) # acesses spritesheet/map so we can get player image
        self.load_images()
        self.current_frame = None
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image = self.spritesheet.get_image(0,0,TILESIZE, TILESIZE)
        self.image = pg.transform.scale(self.image, (TILESIZE*2,TILESIZE*2))
        self.rect = self.image.get_rect()
        self.hit_rect = PLAYER_HIT_RECT.copy()
        self.vel = vec(0,0)
        self.acc = vec(0,0)
        self.pos = vec(x*TILESIZE,y*TILESIZE)
        # animation stuff
        self.last_update = 0
        self.current_frame = 0
        self.dir = "none"
        print('player instantiated')
        print(self.pos)
        self.coins = 0 # Coin counter variable
        self.cofric = -0.05
        self.jumping = False # makes sure character doesn't start jumping/is constantly jumping
        self.held_ball = None # checks if the player is holding the ball, uses None because it stands for what object the player is holding, not whether it is holding the object or not
        self.direction = 1 #used to track position of last pressed key so the character stays in the same place that the last key's direction was pressed
        self.can_pickup = True
        self.pickup_cooldown = 0 #pickup cooldown so the player doesnt instantly pickup the ball after shooting
        self.canjump = True
        self.hit_rect.center = self.pos
        self.charge = 0
        self.max_charge = 100
        self.frozen = False
        self.freeze_end = 0
        self.snowball_charge = 0
        self.max_snowball_charge = 100
        self.snowball_cooldown = 15000
        self.last_snowball = -15000
        self.spawn_pos = self.pos.copy()

    def throw_snowball(self):
        now = pg.time.get_ticks()
        if now - self.last_snowball >= self.snowball_cooldown:
            speed = 300 + self.snowball_charge * 5
            Snowball(self.game, self.pos.x + self.direction * TILESIZE, self.pos.y, self, speed)
            self.snowball_charge = 0
            self.last_snowball = now

    def steal_ball(self, other_player):
        # the line below checks for collision between the other players temporary inflated hit rect because the hit rects were too small and didnt detect eachother when stealing
        if self.hit_rect.colliderect(other_player.hit_rect.inflate(35, 35)):
            if other_player.held_ball and not self.held_ball: # checks if other player has the ball and this player (player 1) isnt holding it
                self.held_ball = other_player.held_ball # switches heldball from player 2 to player 1 in this instance bc we are in player 1's steal function
                other_player.held_ball = None # sets player 2's held ball to none so there woudlnt be 2 balls
                print("stole the ball from player 2")


    def pickup_ball(self):
        if not self.held_ball and self.can_pickup: 
            hits = pg.sprite.spritecollide(self, self.game.all_balls, False) 
            if hits and not hits[0].held:
                self.held_ball = hits[0] #hits[0] stands for the first object it picks up, or the ball, so held_ball is set to the ball itself
                self.held_ball.held = True #ball.held is for if the ball is held or not


# creates function for key presses so that the player can move. Up is negative player speed because 0,0 on the code is in the bottom left corner, so negative speed would make it go up.
    def get_keys(self):
        # self.vel = vec(0,0)
        self.dir = "none" #set to none so the animation is idle
        keys = pg.key.get_pressed()
        if keys[pg.K_a]: 
            self.acc.x = -PLAYER_SPEED 
            self.dir = "left" #sets dir to left to play left walking animation and right dir does the same but opposite direction
        if keys[pg.K_d]:
            # self.vel.x = PLAYER_SPEED
            self.acc.x = PLAYER_SPEED
            self.dir = "right" 
        if keys[pg.K_w]:
            self.jump()
        if keys[pg.K_e]:
            if self.charge < self.max_charge:
                self.charge += 10 # each frame e is held the charge is increased
        else:
            if self.charge > 0: # if e isnt held and its just tapped, then it just shoots it normally
                self.shoot_ball()
        if keys[pg.K_q]:
            self.steal_ball(self.game.player2)
        if keys[pg.K_s]:
            if self.snowball_charge < self.max_snowball_charge:
                            self.snowball_charge += 10 # each frame s is held the charge is increased
        else:
            if self.snowball_charge > 0: # if s isnt held and its just tapped, then it just shoots it normally
                self.throw_snowball()
            
        # check to see if player is moving diagonal, and slows down the player so it doesnt move faster than it is supposed to
        # if self.vel.x != 0 and self.vel.y != 0:
        #     self.vel *= 0.7071
        if self.vel.x != 0 and self.vel.y != 0:
            self.vel.x *= 0.7071
    def jump (self):
        # jump only if standing on a platform
        self.hit_rect.y += 2
        hits = pg.sprite.spritecollide(self, self.game.all_walls, False, collide_hit_rect)
        self.hit_rect.y -= 2
        if hits and not self.jumping:
            self.game.jump_snd.play()
            self.jumping = True
            self.vel.y = -PLAYER_JUMP

    def shoot_ball(self):
        if self.held_ball:
            shoot_delay = pg.time.get_ticks() + 1000 
            self.held_ball.held = False
            self.can_pickup = False
            self.pickup_cooldown = shoot_delay
            speed = 300 + self.charge * 5
            if self.direction == -1: #Checks last direction and shoots based on what direction you were facing 
                #this checks for left direction 
                self.held_ball.vel = vec(-speed,-350) 
            else:
                self.held_ball.vel = vec(speed,-350)
            self.held_ball = None
            self.charge = 0

        

    def animate(self):
        # use the time element to get now
        now = pg.time.get_ticks()
        if self.dir == "none":
            if now - self.last_update > 100:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                bottom = self.rect.bottom
                self.image = self.idle_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom
                if self.direction == 1:
                     self.image = pg.transform.flip(self.image, True, False)
        elif self.dir == "left": # checks to see if player is going left
            if now - self.last_update > 1:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.run_frames)
                bottom = self.rect.bottom
                self.image = self.run_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom
                self.direction = -1 #setting the direction to -1 to remember last pressed key direction
        elif self.dir == "right": # cecks to see if player is going right
            if now - self.last_update > 1:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.run_frames)
                bottom = self.rect.bottom
                self.image = self.run_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom
                new_image = pg.transform.flip(self.image, True, False)
                self.image = new_image
                self.direction = 1 #setting the direction to 1 to remember last pressed key direction

    def load_images(self): #images loaded by taking the pixel location of the image and multiplying it by tile size because it is  (however many images there are) * 32, by 32
            #self idle frames self explanatory, runs idle frame or when dir is "none"
            self.idle_frames = [pg.transform.scale(self.spritesheet.get_image(TILESIZE*0,0, TILESIZE, TILESIZE),(TILESIZE*1.5,TILESIZE*1.5))]
            #run frames is when player is walking, only using left walking frames because right walking frames is just left mirrored
            self.run_frames = [pg.transform.scale(self.spritesheet.get_image(TILESIZE*1,0,TILESIZE, TILESIZE), (TILESIZE*1.5,TILESIZE*1.5)),
            pg.transform.scale(self.spritesheet.get_image(TILESIZE*2,0,TILESIZE, TILESIZE), (TILESIZE*1.5,TILESIZE*1.5)),
            pg.transform.scale(self.spritesheet.get_image(TILESIZE*3,0,TILESIZE, TILESIZE), (TILESIZE*1.5,TILESIZE*1.5)),
            pg.transform.scale(self.spritesheet.get_image(TILESIZE*4,0,TILESIZE, TILESIZE), (TILESIZE*1.5,TILESIZE*1.5)),
            pg.transform.scale(self.spritesheet.get_image(TILESIZE*5,0,TILESIZE, TILESIZE), (TILESIZE*1.5,TILESIZE*1.5)),
            pg.transform.scale(self.spritesheet.get_image(TILESIZE*6,0,TILESIZE, TILESIZE), (TILESIZE*1.5,TILESIZE*1.5)),
            pg.transform.scale(self.spritesheet.get_image(TILESIZE*7,0,TILESIZE, TILESIZE), (TILESIZE*1.5,TILESIZE*1.5)),
            pg.transform.scale(self.spritesheet.get_image(TILESIZE*8,0,TILESIZE, TILESIZE), (TILESIZE*1.5,TILESIZE*1.5)),
            pg.transform.scale(self.spritesheet.get_image(TILESIZE*9,0,TILESIZE, TILESIZE), (TILESIZE*1.5,TILESIZE*1.5)),
            pg.transform.scale(self.spritesheet.get_image(TILESIZE*10,0,TILESIZE, TILESIZE), (TILESIZE*1.5,TILESIZE*1.5)),
            pg.transform.scale(self.spritesheet.get_image(TILESIZE*11,0,TILESIZE, TILESIZE), (TILESIZE*1.5,TILESIZE*1.5)),
            pg.transform.scale(self.spritesheet.get_image(TILESIZE*12,0,TILESIZE, TILESIZE), (TILESIZE*1.5,TILESIZE*1.5)),
            pg.transform.scale(self.spritesheet.get_image(TILESIZE*13,0,TILESIZE, TILESIZE), (TILESIZE*1.5,TILESIZE*1.5)),
            pg.transform.scale(self.spritesheet.get_image(TILESIZE*14,0,TILESIZE, TILESIZE), (TILESIZE*1.5,TILESIZE*1.5))
            ]
                            
    def update(self):
        if pg.time.get_ticks() < self.game.kickoff_end:
            self.vel = vec(0,0)
            self.acc = vec(0,0)
            return 
        if self.frozen:
            if pg.time.get_ticks() >= self.freeze_end:
                self.frozen = False
            else:
                self.vel = vec(0,0)
                self.acc = vec(0,0)
                return
        # self.acc = vec(0,0)
        # self.get_keys()
        self.animate()
        self.acc = vec(0,PLAYER_GRAV) #Player has gravity pushed upon it at all times
        self.get_keys()
        self.acc. x += self.vel.x * PLAYER_FRICTION 
        self.acc. y += self.vel.y * PLAYER_FRICTION
        self.vel += self.acc
        if abs(self.vel.x) <0.1:
            self.vel.x = 0
        if abs(self.vel.y) <0.1:
            self.vel.y = 0
        # self.rect.center = self.pos
        self.pos += self.vel + 0.5 * self.acc
        hits = pg.sprite.spritecollide(self, self.game.all_balls, False)
        # if hits:
        #     for i in range(100):
        #         Particle(self.game, hits[0].pos.x, hits[0].pos.y) #Hits[0] is where the player first hits the coin, so the particles spawn where it first hits
            # when picking up the coin, it adds to the coin counter and plays the pickup audio
            # self.coins += 1
            # self.game.pickup_snd.play()
            # self.game.score += 1
        # self.pos += self.vel * self.game.dt
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls, 'x') # adds collision between player and walls
        collide_with_players(self, self.game.player2, 'x') # adds player x collision between player 1 and player 2
        self.hit_rect.centery = self.pos.y
        if collide_with_walls(self, self.game.all_walls, 'y'):
            self.jumping = False
        collide_with_players(self, self.game.player2, 'y') # adds player y collision
        self.rect.center = self.hit_rect.center
        self.pickup_ball() 
        if self.held_ball: # sets the balls position to the player, so it follows the player
            self.held_ball.pos = vec(self.pos.x + self.direction*TILESIZE, self.pos.y + TILESIZE * 0.2) #sets the ball's position to the player's position + whatever direction the player is facing plus a little more so the ball is infront of the player, this is to show that the player is in possession of the ball
            self.held_ball.rect.center = self.held_ball.pos # sets ball center rect pos and player pos to the same
        if not self.can_pickup: #if it cant pick the ball up, have a cooldown for the player so it cant instantly pick up the ball when its shooting so the shoot function works
            if pg.time.get_ticks () >= self.pickup_cooldown:
                self.can_pickup = True
        
# Mr cozort if youre reading this im not putting comments in player two because its the same as player 1, therefore if you want to see the comments for player two go to player one

class PlayerTwo(Sprite): #mirrors the normal player
    def __init__(self, game, x, y):
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "spritesheet.png")) # acesses spritesheet/map so we can get player image
        self.load_images()
        self.current_frame = None
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image = self.spritesheet.get_image(32,0,TILESIZE, TILESIZE)
        self.image = pg.transform.scale(self.image, (TILESIZE*2,TILESIZE*2))
        self.rect = self.image.get_rect()
        self.hit_rect = PLAYER_HIT_RECT.copy()  # I asked ai why my hit rect for my jump wasnt working and it told me that it was because they have the same hit rect which is why i added .copy()
        self.vel = vec(0,0)
        self.acc = vec(0,0)
        self.pos = vec(x*TILESIZE,y*TILESIZE)
        # animation stuff
        self.last_update = 0
        self.current_frame = 0
        self.dir = "none"
        print('player instantiated')
        print(self.pos)
        self.coins = 0 # Coin counter variable
        self.cofric = -0.05
        self.jumping = False # makes sure character doesn't start jumping/is constantly jumping
        self.held_ball = None # checks if the player is holding the ball, uses None because it stands for what object the player is holding, not whether it is holding the object or not
        self.direction = -1 
        self.can_pickup = True
        self.pickup_cooldown = 0
        self.hit_rect.center = self.pos #ai also told me to do this
        self.charge = 0
        self.max_charge = 100
        self.frozen = False
        self.freeze_end = 0
        self.snowball_charge = 0
        self.max_snowball_charge = 100
        self.snowball_cooldown = 15000
        self.last_snowball = -15000
        self.spawn_pos = self.pos.copy()

    def throw_snowball(self):
        now = pg.time.get_ticks()
        if now - self.last_snowball >= self.snowball_cooldown:
            speed = 300 + self.snowball_charge * 5
            Snowball(self.game, self.pos.x + self.direction * TILESIZE, self.pos.y, self, speed)
            self.snowball_charge = 0
            self.last_snowball = now

    def steal_ball(self, other_player):
        if self.hit_rect.colliderect(other_player.hit_rect.inflate(35, 35)): 
            if other_player.held_ball and not self.held_ball:
                self.held_ball = other_player.held_ball
                other_player.held_ball = None
                print("stole that ball!")

    def pickup_ball(self):
        if not self.held_ball and self.can_pickup: 
            hits = pg.sprite.spritecollide(self, self.game.all_balls, False) 
            if hits and not hits[0].held:
                self.held_ball = hits[0] #hits[0] stands for the first object it picks up, or the ball, so held_ball is set to the ball itself
                self.held_ball.held = True #ball.held is for if the ball is held or not


# creates function for key presses so that the player can move. Up is negative player speed because 0,0 on the code is in the bottom left corner, so negative speed would make it go up.
    def get_keys(self):
        # self.vel = vec(0,0)
        self.dir = "none" 
        keys = pg.key.get_pressed()
        if keys[pg.K_j]: 
            self.acc.x = -PLAYER_SPEED 
            self.dir = "left"
        if keys[pg.K_l]:
            # self.vel.x = PLAYER_SPEED
            self.acc.x = PLAYER_SPEED
            self.dir = "right"
        if keys[pg.K_i]:
            self.jump()
        if keys[pg.K_u]:
            if self.charge < self.max_charge:
                self.charge += 10 # each frame e is held the charge is increased
        else:
            if self.charge > 0: # if e isnt held and its just tapped, then it just shoots it normally
                self.shoot_ball()
        if keys[pg.K_o]:
            self.steal_ball(self.game.player)
        if keys[pg.K_k]:
            if self.snowball_charge < self.max_snowball_charge:
                            self.snowball_charge += 10 # each frame s is held the charge is increased
        else:
            if self.snowball_charge > 0: # if s isnt held and its just tapped, then it just shoots it normally
                self.throw_snowball()
            
        # check to see if player is moving diagonal, and slows down the player so it doesnt move faster than it is supposed to
        # if self.vel.x != 0 and self.vel.y != 0:
        #     self.vel *= 0.7071
        if self.vel.x != 0 and self.vel.y != 0:
            self.vel.x *= 0.7071
    def jump (self):
        # jump only if standing on a platform
        self.hit_rect.y += 2
        hits = pg.sprite.spritecollide(self, self.game.all_walls, False, collide_hit_rect)
        self.hit_rect.y -= 2
        if hits and not self.jumping:
            self.game.jump_snd.play()
            self.jumping = True
            self.vel.y = -PLAYER_JUMP

    def shoot_ball(self):
        if self.held_ball:
            shoot_delay = pg.time.get_ticks() + 1000 
            self.held_ball.held = False
            self.can_pickup = False
            self.pickup_cooldown = shoot_delay
            speed = 300 + self.charge * 5
            if self.direction == -1: #Checks last direction and shoots based on what direction you were facing 
                #this checks for left direction 
                self.held_ball.vel = vec(-speed,-350) 
            else:
                self.held_ball.vel = vec(speed,-350)
            self.held_ball = None
            self.charge = 0

        

    def animate(self):
        # use the time element to get now
        now = pg.time.get_ticks()
        if self.dir == "none":
            if now - self.last_update > 100:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                bottom = self.rect.bottom
                self.image = self.idle_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom
                if self.direction == 1:
                     self.image = pg.transform.flip(self.image, True, False)
        elif self.dir == "left":
            if now - self.last_update > 1:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.run_frames)
                bottom = self.rect.bottom
                self.image = self.run_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom
                self.direction = -1
        elif self.dir == "right":
            if now - self.last_update > 1:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.run_frames)
                bottom = self.rect.bottom
                self.image = self.run_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom
                new_image = pg.transform.flip(self.image, True, False)
                self.image = new_image
                self.direction = 1

    def load_images(self): #images loaded by taking the pixel location of the image and multiplying it by tile size because it is  (however many images there are) * 32, by 32
            # if self.direction == -1:
            #     self.idle_frames = [self.spritesheet.get_image(TILESIZE*0,0, TILESIZE, TILESIZE)]
            # else:
            #     self.idle_frames = [self.spritesheet.get_image(TILESIZE*15,0, TILESIZE, TILESIZE)]
            self.idle_frames = [pg.transform.scale(self.spritesheet.get_image(TILESIZE*32,0, TILESIZE, TILESIZE),(TILESIZE*1.5,TILESIZE*1.5))]
            self.run_frames = [pg.transform.scale(self.spritesheet.get_image(TILESIZE*33,0,TILESIZE, TILESIZE), (TILESIZE*1.5,TILESIZE*1.5)),
            pg.transform.scale(self.spritesheet.get_image(TILESIZE*34,0,TILESIZE, TILESIZE), (TILESIZE*1.5,TILESIZE*1.5)),
            pg.transform.scale(self.spritesheet.get_image(TILESIZE*35,0,TILESIZE, TILESIZE), (TILESIZE*1.5,TILESIZE*1.5)),
            pg.transform.scale(self.spritesheet.get_image(TILESIZE*36,0,TILESIZE, TILESIZE), (TILESIZE*1.5,TILESIZE*1.5)),
            pg.transform.scale(self.spritesheet.get_image(TILESIZE*37,0,TILESIZE, TILESIZE), (TILESIZE*1.5,TILESIZE*1.5)),
            pg.transform.scale(self.spritesheet.get_image(TILESIZE*38,0,TILESIZE, TILESIZE), (TILESIZE*1.5,TILESIZE*1.5)),
            pg.transform.scale(self.spritesheet.get_image(TILESIZE*39,0,TILESIZE, TILESIZE), (TILESIZE*1.5,TILESIZE*1.5)),
            pg.transform.scale(self.spritesheet.get_image(TILESIZE*40,0,TILESIZE, TILESIZE), (TILESIZE*1.5,TILESIZE*1.5)),
            pg.transform.scale(self.spritesheet.get_image(TILESIZE*41,0,TILESIZE, TILESIZE), (TILESIZE*1.5,TILESIZE*1.5)),
            pg.transform.scale(self.spritesheet.get_image(TILESIZE*42,0,TILESIZE, TILESIZE), (TILESIZE*1.5,TILESIZE*1.5)),
            pg.transform.scale(self.spritesheet.get_image(TILESIZE*43,0,TILESIZE, TILESIZE), (TILESIZE*1.5,TILESIZE*1.5)),
            pg.transform.scale(self.spritesheet.get_image(TILESIZE*44,0,TILESIZE, TILESIZE), (TILESIZE*1.5,TILESIZE*1.5)),
            pg.transform.scale(self.spritesheet.get_image(TILESIZE*45,0,TILESIZE, TILESIZE), (TILESIZE*1.5,TILESIZE*1.5)),
            pg.transform.scale(self.spritesheet.get_image(TILESIZE*46,0,TILESIZE, TILESIZE), (TILESIZE*1.5,TILESIZE*1.5))
            ]
                            
    def update(self):
        if pg.time.get_ticks() < self.game.kickoff_end:
                    self.vel = vec(0,0)
                    self.acc = vec(0,0)
                    return 
        # self.acc = vec(0,0)
        # self.get_keys()
        if self.frozen:
            if pg.time.get_ticks() >= self.freeze_end:
                self.frozen = False
            else:
                self.vel = vec(0,0)
                self.acc = vec(0,0)
                return
        self.animate()
        self.acc = vec(0,PLAYER_GRAV) #Player has gravity pushed upon it at all times
        self.get_keys()
        self.acc. x += self.vel.x * PLAYER_FRICTION 
        self.acc. y += self.vel.y * PLAYER_FRICTION
        self.vel += self.acc
        if abs(self.vel.x) <0.1:
            self.vel.x = 0
        if abs(self.vel.y) <0.1:
            self.vel.y = 0
        # self.rect.center = self.pos
        self.pos += self.vel + 0.5 * self.acc
        hits = pg.sprite.spritecollide(self, self.game.all_balls, False)
        # if hits:
        #     for i in range(100):
        #         Particle(self.game, hits[0].pos.x, hits[0].pos.y) #Hits[0] is where the player first hits the coin, so the particles spawn where it first hits
            # when picking up the coin, it adds to the coin counter and plays the pickup audio
            # self.coins += 1
            # self.game.pickup_snd.play()
            # self.game.score += 1
        # self.pos += self.vel * self.game.dt
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls, 'x') 
        collide_with_players(self, self.game.player, 'x') # this is the only "unique" comment in player 2 bc this line uniqueely adds player 2 x collision with player 1 collision
        self.hit_rect.centery = self.pos.y
        if collide_with_walls(self, self.game.all_walls, 'y'):
            self.jumping = False
        collide_with_players(self, self.game.player, 'y') # this is also unique because it does the same as the x collision above, but for y
        self.rect.center = self.hit_rect.center
        self.pickup_ball()
        if self.held_ball:
            self.held_ball.pos = vec(self.pos.x + self.direction*TILESIZE, self.pos.y + TILESIZE * 0.2) #sets the ball's position to the player's position + whatever direction the player is facing plus a little more so the ball is infront of the player, this is to show that the player is in possession of the ball
            self.held_ball.rect.center = self.held_ball.pos
        if not self.can_pickup:
            if pg.time.get_ticks () >= self.pickup_cooldown:
                self.can_pickup = True

class Wall(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_walls
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image.fill(GREEN)
        self.rect = self.image.get_rect()
        self.vx, self.vy = 0,0
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.rect.x = self.x
        self.rect.y = self.y
        # print("wall initialized")
        # print(self.rect.x)
        # print(self.rect.y)

class Mob(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_mobs
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png")) # gets image for mob from sprite sheet
        self.load_images()
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image = self.spritesheet.get_image(0,0,TILESIZE, TILESIZE) 
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.rect = self.image.get_rect()
        self.speed = 100
        self.vel = vec(0,0)
        self.pos = vec(x*TILESIZE,y*TILESIZE)
        self.vx, self.vy = 500,0
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.rect.x = self.x
        self.rect.y = self.y
        self.dir = "none"
        self.last_update = 0
        self.current_frame = 0
        self.hit_rect = MOB_HIT_RECT
        print("mob initialized")
        print(self.rect.x)
        print(self.rect.y)


    def animate(self):
            # use the time element to get now
            now = pg.time.get_ticks()
            if self.dir == "none":
                if now - self.last_update > 350: # changed to 350 so the animation is faster
                    self.last_update = now
                    self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                    bottom = self.rect.bottom
                    self.image = self.idle_frames[self.current_frame]
                    # self.image.set_colorkey(BLACK)
                    self.rect = self.image.get_rect()
                    self.rect.bottom = bottom
            elif self.dir == "right":
                pass
             
    def chase(self, obj): 
        if self.pos.x < obj.pos.x: #obj in this scenario would be the player, therefore if the position of the player is greater that means the player is right of the mob 
            self.vel.x = self.speed
            self.dir = "right"
        elif self.pos.x > obj.pos.x: # same principle accounts for when the mob has a greater position so the mob would have to move left because it is right of the player
            self.vel.x = -self.speed
            self.dir = "left"
        else:
            self.vel.x = 0 #if it is in the same position of the player then the mob doesnt move

        if self.pos.y < obj.pos.y: #same principles for left and right movement applied for up and down
            self.vel.y = self.speed
        elif self.pos.y > obj.pos.y:
            self.vel.y = -self.speed 
        else:
            self.vel.y = 0

    def load_images(self):
        self.idle_frames = [self.spritesheet.get_image(TILESIZE*6,0,TILESIZE, TILESIZE),
                            self.spritesheet.get_image(TILESIZE*7,0,TILESIZE, TILESIZE),
                            self.spritesheet.get_image(TILESIZE*8,0,TILESIZE, TILESIZE)
        ]
                                    

        
    def update(self):
        self.animate()
        if self.game.player:
            self.chase(self.game.player)
        self.rect.center = self.pos
        self.pos += self.vel * self.game.dt
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls, 'x')
        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.all_walls, 'y')
        self.rect.center = self.hit_rect.center

class Particle(Sprite):
    def __init__(self, game, x , y):
        self.groups = game.all_sprites, game.all_particles
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE/8, TILESIZE/8))
        self.image.fill(WHITE)
        self.rect = self.image.get_rect()
        self.vel = vec(randint(-180,180), randint(-180,180)) #causes the particles to move in random vectors/directions ranging from 1 through 25
        self.pos = vec(x,y)
        self.speed = .5 # speed of particles movement
        self.countdown = Timer() 
        # if self.speed == 0:
        #     self.speed == 2
        self.countdown.event_time = floor(pg.time.get_ticks()/1000)
        print(self.pos.x)
        print(self.pos.y)
        print(str(len(self.game.all_particles)))

    def update(self):
        # self.countdown.ticking()
        print(self.countdown.get_delta())
        self.pos += self.vel * self.speed * self.game.dt
        # use the countdown to eliminate particles after 2 seconds
        if self.countdown.get_delta() > 2: 
            self.kill()
            print("im dead")
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y

class Coin(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_coins 
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image.fill(BGCOLOR)
        pg.draw.circle(self.image, YELLOW, (16,16), 16) # Draws circle for image because it is a coin, not a square
        self.rect = self.image.get_rect()
        self.pos = vec(x*TILESIZE, y*TILESIZE)
        self.vx, self.vy = 0,0
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.rect.x = self.x
        self.rect.y = self.y

    def load_images(self): #grabs coin image from spritesheet (0,0) because it is the first image
        self.idle_frames = [self.spritesheet.get_image(0,0,TILESIZE, TILESIZE)
                        ]

class Soccerball(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_balls
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "spritesheet.png"))
        self.image = self.spritesheet.get_image(TILESIZE*64,0,TILESIZE, TILESIZE)
        self.rect = self.image.get_rect()
        # self.image.set_colorkey(BLACK)
        self.pos = vec(x*TILESIZE, y*TILESIZE)
        self.vx, self.vy = 0,0
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.rect.x = self.x
        self.rect.y = self.y
        self.vel = vec(0,0)
        self.acc = vec(0,0)
        self.hit_rect = BALL_HIT_RECT.copy()
        self.held = False
        self.dir = "none"
        self.last_update = 0
        self.current_frame = 0
        self.hit_rect.center = self.pos


    def animate(self):
            # use the time element to get now
            now = pg.time.get_ticks()
            if self.dir == "none":
                if now - self.last_update > 100:
                    self.last_update = now
                    self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                    bottom = self.rect.bottom
                    self.image = self.idle_frames[self.current_frame]
                    self.rect = self.image.get_rect()
                    self.rect.bottom = bottom
                    
                    
            elif self.dir == "left":
                if now - self.last_update > 100:
                    self.last_update = now
                    self.current_frame = (self.current_frame + 1) % len(self.run_frames)
                    bottom = self.rect.bottom
                    self.image = self.run_frames[self.current_frame]
                    self.rect = self.image.get_rect()
                    self.rect.bottom = bottom
                    self.direction = -1
                    
            elif self.dir == "right":
                if now - self.last_update > 100:
                    self.last_update = now
                    self.current_frame = (self.current_frame + 1) % len(self.run_frames)
                    bottom = self.rect.bottom
                    self.image = self.run_frames[self.current_frame]
                    self.rect = self.image.get_rect()
                    self.rect.bottom = bottom
                    new_image = pg.transform.flip(self.image, True, False)
                    self.image = new_image
                    self.direction = 1
                    

    def load_images(self):
        self.idle_frames = [self.spritesheet.get_image(TILESIZE*64,0,TILESIZE, TILESIZE)
        ]
        self.run_frames = [self.spritesheet.get_image(TILESIZE*65,0,TILESIZE, TILESIZE),
                           self.spritesheet.get_image(TILESIZE*66,0,TILESIZE, TILESIZE),
                           self.spritesheet.get_image(TILESIZE*67,0,TILESIZE, TILESIZE)]

    def update(self):
        if self.vel.x > 0: 
            self.dir = "right"
        elif self.vel.x < 0:
            self.dir = "left"
        if not self.held:   
            # self.vel = vec(0,BALL_GRAV)
            self.vel.y += BALL_GRAV
            self.rect.center = self.pos
            self.pos += self.vel * self.game.dt
            self.hit_rect.centerx = self.pos.x
            collide_with_walls(self, self.game.all_walls, 'x') # adds wall x collision 
            self.hit_rect.centery = self.pos.y
            collide_with_walls(self, self.game.all_walls, 'y') # adds wall y collision
            self.rect.center = self.hit_rect.center
        hits = pg.sprite.spritecollide(self, self.game.all_goalboxes, False)
        if hits:
            # I asked chatgpt to help me find a way to seperate the goals and it told me to use isinstance
            if isinstance(hits[0], Goalbox): #hits[0] represents which goal it hits first, so if it his goalbox1 then it will count for goalbox 1's score, and the same goes for goalbox 2
                self.game.score2 += 1
                self.game.reset_players()
                for i in range(100):
                    Particle(self.game, hits[0].rect.centerx, hits[0].rect.centery)
                self.kill()
                newball = Soccerball(self.game, self.x // TILESIZE, self.y // TILESIZE)
                # this block of code makes it so that after the player scores by walking the ball into the goal, they can pickup the ball again
                self.game.player2.can_pickup = True
                self.game.player.can_pickup = True 
                self.game.player.held_ball = None
                self.game.player2.held_ball = None
                
            if isinstance(hits[0], Goalbox2):
                self.game.score1 += 1
                self.game.reset_players()
                for i in range(100):
                    Particle(self.game, hits[0].rect.centerx, hits[0].rect.centery)
                self.kill()
                newball = Soccerball(self.game, self.x // TILESIZE, self.y // TILESIZE)
                # this block of code makes it so that after the player scores by walking the ball into the goal, they can pickup the ball again
                self.game.player2.can_pickup = True
                self.game.player.can_pickup = True
                self.game.player2.can_pickup = True
                self.game.player.held_ball = None
                self.game.player2.held_ball = None 
                
            
            
            

class Goalbox(Sprite):
    def __init__(self, game, x, y):
            self.groups = game.all_sprites, game.all_goalboxes
            Sprite.__init__(self, self.groups)
            self.game = game
            self.spritesheet = Spritesheet(path.join(self.game.img_dir, "spritesheet.png"))
            self.image = self.spritesheet.get_image(TILESIZE*72,0,TILESIZE, TILESIZE)
            self.image = pg.transform.scale(self.image, (TILESIZE*3,TILESIZE*3.2))
            self.rect = self.image.get_rect()
            self.vx, self.vy = 0,0
            self.x = x*TILESIZE
            self.y = y*TILESIZE
            self.rect.x = self.x
            self.rect.y = self.y
            self.hit_rect = GOAL_HIT_RECT

class Goalbox2(Sprite):
    def __init__(self, game, x, y):
            self.groups = game.all_sprites, game.all_goalboxes
            Sprite.__init__(self, self.groups)
            self.game = game
            self.spritesheet = Spritesheet(path.join(self.game.img_dir, "spritesheet.png"))
            self.image = self.spritesheet.get_image(TILESIZE*73,0,TILESIZE, TILESIZE)
            self.image = pg.transform.scale(self.image, (TILESIZE*3,TILESIZE*3.2))
            self.rect = self.image.get_rect()
            self.vx, self.vy = 0,0
            self.x = x*TILESIZE
            self.y = y*TILESIZE
            self.rect.x = self.x
            self.rect.y = self.y
            self.hit_rect = GOAL_HIT_RECT

class Snowball(Sprite):
        def __init__(self, game, x, y, player, speed):
            self.groups = game.all_sprites, game.all_snowballs
            Sprite.__init__(self, self.groups)
            self.game = game
            self.player = player
            self.spritesheet = Spritesheet(path.join(self.game.img_dir, "projectiles_spritesheet.png"))
            self.image = self.spritesheet.get_image(TILESIZE*0,0,TILESIZE, TILESIZE)
            self.image = pg.transform.scale(self.image, (TILESIZE*1,TILESIZE*1))
            self.rect = self.image.get_rect()
            self.vx, self.vy = 0,0
            self.pos = vec(x,y)
            self.rect.center = self.pos
            self.hit_rect = SNOWBALL_HIT_RECT.copy()
            self.speed = speed
            self.vel = vec(player.direction * self.speed, 0)


        def update(self):
            self.pos += self.vel * self.game.dt
            self.rect.center = self.pos
            self.hit_rect.center = self.pos
            if self.rect.right < 0 or self.rect.left > WIDTH:
                self.kill()
            if self.player == self.game.player:
                other = self.game.player2
            else:
                other = self.game.player
            if self.rect.colliderect(other.hit_rect):
                other.frozen = True
                other.freeze_end = pg.time.get_ticks() + 2000
                FreezeEffect(other)
                self.kill()

class FreezeEffect(Sprite):
        def __init__(self, player):
            self.groups = player.game.all_sprites
            Sprite.__init__(self, self.groups)
            self.player = player
            self.game = player.game
            self.spritesheet = Spritesheet(path.join(self.game.img_dir, "projectiles_spritesheet.png"))
            self.image = self.spritesheet.get_image(TILESIZE*1,0,TILESIZE, TILESIZE)
            self.image = pg.transform.scale(self.image, (TILESIZE*1,TILESIZE*1))
            self.rect = self.image.get_rect()

        def update(self):
            self.rect.midbottom = self.player.rect.midtop # I asked chatgpt how i could position the freeze effect directly above the player and it told me that i should use midbottom and midtop
            # basically what this line above does is finds the mid top of the players hitbox and places the freeze sprites mid bottom on top of it
            if not self.player.frozen:
                self.kill()            