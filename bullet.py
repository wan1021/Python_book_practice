import pygame
from pygame.sprite import Sprite

class Bullet(Sprite):
    '''管理子弹的类'''
    def __init__(self,ai_game):
        super().__init__() #写注释
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        self.color = self.settings.bullet_color

     #在(0,0)处创建一个表示子弹的矩形，再设置正确的位置
        self.rect = pygame.Rect(0,0,self.settings.bullet_width,
                                self.settings.bullet_height)
        self.rect.midtop = ai_game.ship.rect.midtop
        #rect是子弹的属性，用midtop将子弹放在飞船顶部
        #用浮点数表示子弹位置
        self.y = float(self.rect.y)

    def update(self):
        '''向上移动子弹'''
        #更新子弹的准确位置
        self.y -= self.settings.bullet_speed
        #更新子弹的rect
        self.rect.y = self.y

    def draw_bullet(self):
        '''绘制子弹'''
        pygame.draw.rect(self.screen,self.color,self.rect)


