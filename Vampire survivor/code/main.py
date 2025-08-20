from settings import *
from player import *
from sprites import *
from groups import AllGroups
from random import randint, choice
from pytmx.util_pygame import load_pygame

pygame.init()



class Game():
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Vamp Shooter")
        self.clock = pygame.time.Clock()
        
        self.all_groups = AllGroups()
        self.collision_sprites = pygame.sprite.Group()
        self.bullet_sprites = pygame.sprite.Group()
        self.enemy_sprites = pygame.sprite.Group()

        #music
        self.game_music = pygame.mixer.Sound(join("audio", "music.wav"))
        self.game_music.play()
        self.shoot_sound = pygame.mixer.Sound(join("audio", "shoot.wav"))
        self.hit_sound = pygame.mixer.Sound(join("audio", "impact.ogg"))

        # bullet constants
        self.can_shoot = True
        self.bullet_timer = 0
        self.bullet_cooldown = 100

        #enemy constants
        self.enemy_list = ["bat", "blob", "skeleton"]
        self.spawn_positions = []
        self.enemy_spawn_event = pygame.event.custom_type()
        pygame.time.set_timer(self.enemy_spawn_event,500)

        self.load_images()
        self.setup()
        

        

        self.running = True
    
    def load_images(self):
        self.bullet_surf = pygame.image.load(join("images", "gun", "bullet.png")).convert_alpha()
        
        folders = list(walk(join("images", "enemies")))[0][1]
        self.enemy_frames = {}
        for folder in folders:
            for folder_path, _, file_names in walk(join("images", "enemies", folder)):
                self.enemy_frames[folder] = []
                for file_name in sorted(file_names, key= lambda name: int(name.split(".")[0])):
                    full_path = join(folder_path, file_name)
                    surf = pygame.image.load(full_path).convert_alpha()
                    self.enemy_frames[folder].append(surf)
    
    def setup(self):
        map = load_pygame(join("data", "maps", "world.tmx"))
        for obj in map.get_layer_by_name("Collisions"):
            surf = pygame.Surface((obj.width, obj.height))
            Collision_sprites((obj.x, obj.y), surf,  self.collision_sprites)
        for x,y, image in  map.get_layer_by_name("Ground").tiles():
            Sprites((x * TILE_SIZE, y * TILE_SIZE), image, self.all_groups)
        for obj in map.get_layer_by_name("Objects"):
            Collision_sprites((obj.x, obj.y), obj.image, (self.all_groups, self.collision_sprites))
        for obj in map.get_layer_by_name("Entities"):
            if obj.name == "Player":
                self.player = Player((obj.x,obj.y),self.all_groups, self.collision_sprites)
                self.gun = Gun(self.player, self.all_groups)
            else:
                self.spawn_positions.append((obj.x, obj.y))
        
    def bullet_collissions(self):
        if self.bullet_sprites:
            for bullet in self.bullet_sprites:
                collision_sprites = pygame.sprite.spritecollide(bullet, self.enemy_sprites, False, pygame.sprite.collide_mask) 
                if collision_sprites:
                    self.hit_sound.play()
                    for sprite in collision_sprites:
                        sprite.destroy() 
                    bullet.kill()
    
    def player_collisions(self):
        if pygame.sprite.spritecollide(self.player, self.enemy_sprites,False, pygame.sprite.collide_mask):
            self.running = False
        
    def input(self):
        if pygame.mouse.get_pressed()[0] and self.can_shoot == True:
            pos = self.gun.rect.center + self.gun.player_direction * 50
            Bullet(self.bullet_surf, pos, self.gun.player_direction, (self.all_groups, self.bullet_sprites))
            self.shoot_sound.play()
            self.can_shoot = False
            self.bullet_timer = pygame.time.get_ticks()
    
    def gun_timer(self):
        if not self.can_shoot:
            current_time = pygame.time.get_ticks()
            if current_time-self.bullet_timer >= self.bullet_cooldown:
                self.can_shoot = True

    def run(self):

        while self.running:
            dt = self.clock.tick()/1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                if event.type == self.enemy_spawn_event:
                    Enemies(choice(list(self.enemy_frames.values())), self.player, choice(self.spawn_positions), (self.all_groups, self.enemy_sprites), self.collision_sprites, self.bullet_sprites)
                    

            self.gun_timer()
            self.input()
            

            self.all_groups.update(dt)
            self.bullet_collissions()
            self.player_collisions()
            
            self.screen.fill("black")
            self.all_groups.draw(self.player.rect.center)
            
            pygame.display.update()

        pygame.quit

if __name__ == "__main__":    
    game = Game()
    game.run()