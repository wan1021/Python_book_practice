class Settings:
    '''储存《外星人入侵》中所有设置的类'''
    def __init__(self):
        '''初始化游戏的设置'''
        #屏幕设置
        self.screen_width = 1200
        self.screen_height = 800
        self.bg_color = (230,230,230)#操，又把下划线打成点了
        self.ship_speed = 1.5#每次移动1.5像素
        self.ship_limit = 3
        #设置子弹
        self.bullet_speed = 2.5
        self.bullet_width = 3
        self.bullet_height = 15
        self.bullet_color = (60,60,60)
        self.bullets_allowed = 3 #现在屏幕上最多只能有3个子弹
        #设置外星人
        self.alien_speed = 1.0
        self.fleet_drop_speed = 10
        #fleet_direction为1的表示向右移动，为-1表示向左移动
        #以什么速度加快游戏的节奏
        self.speedup_scale = 1.1
        self.score_scale = 1.5 #外星人分数的提高速度
        self.initialize_dynamic_settings()

    def initialize_dynamic_settings(self):
        '''初始化随游戏进行而变化'''
        self.ship_speed = 1.5
        self.bullet_speed = 2.5
        self.alien_speed = 1.0
        self.fleet_direction = 1 #注释在上面，懒得在这里写了
        self.alien_points = 50 #计分

    def increase_speed(self):
        '''提高速度'''
        self.ship_speed *= self.speedup_scale
        self.bullet_speed *= self.speedup_scale
        self.alien_speed *= self.speedup_scale

        self.alien_points = int(self.alien_points * self.score_scale)
        print(self.alien_points)






