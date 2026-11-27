import sys #这个库是用来关闭程序的
from time import sleep

import pygame

from settings import Settings
from game_stats import GameStats
from ship import Ship
from bullet import Bullet
from alien import Alien
from button import Button
from scoreboard import Scoreboard

class AlienInvasion:
    '''管理游戏资源和行为的类,(注意：类的注释别用井号，我试过了，会有红波浪线'''
    def __init__(self): #关于这里为什么只有一个self，需要传入数据的才需要写进括号里，只接收数据的话，不能写进括号里
        '''初始化游戏并创建游戏资源'''
        pygame.init()
        self.clock = pygame.time.Clock() #定义一个时钟，使帧率和游戏的运行速度一致
        self.settings = Settings()

        self.screen = pygame.display.set_mode((0,0),pygame.FULLSCREEN) #创建游戏窗口
        self.settings.screen_width = self.screen.get_rect().width #rect是矩形对象
        self.settings.screen_height = self.screen.get_rect().height

        pygame.display.set_caption('Alien Invasion')#设置在游戏窗口左上角
        self.stats = GameStats(self) #这个实例用于储存游戏统计信息
        self.sb = Scoreboard(self)
        self.ship = Ship(self)
        self.bullets = pygame.sprite.Group()
        self.aliens = pygame.sprite.Group()

        self._create_fleet() #外星人编组
        self.game_active = False #游戏启动后处于非活动状态
        #创建Play按钮
        self.play_button = Button(self,'Play')

    def _create_fleet(self):
        '''创建一个外星人舰队'''
        '''接下来要创建一行外星人'''
        #让外星人的间距为外星人的宽度和高度
        #创建一个外星人
        alien = Alien(self)
        alien_width,alien_height = alien.rect.size

        current_x,current_y = alien_width,alien_height
        while current_y < (self.settings.screen_height - 3*alien_height):
            while current_x < (self.settings.screen_width - 2 * alien_width):
                self._create_alien(current_x,current_y)
                current_x += 2*alien_width

            #添加一行外星人后，重置x并递增y值
            current_x = alien_width
            current_y += 2*alien_height



    def _create_alien(self,x_position,y_position):
            '''创建一个外星人放进去'''
            new_alien = Alien(self)
            new_alien.x = x_position
            new_alien.rect.x = x_position
            new_alien.rect.y = y_position
            self.aliens.add(new_alien)

    def _check_fleet_edges(self):
        '''如果有外星人到达边缘'''
        for alien in self.aliens.sprites():
            if alien.check_edges():
                self._change_fleet_direction()
                break

    def _change_fleet_direction(self):
        '''将整个舰队向下移动，并改变它们的方向'''
        for alien in self.aliens.sprites():
            alien.rect.y += self.settings.fleet_drop_speed
        self.settings.fleet_direction *= -1


    def run_game(self):
        '''开始游戏的主循环'''
        while True:
            self._check_events()

            if self.game_active:
                self.ship.update()
                self._update_bullets()
                self._update_aliens()
            self._update_screen()
            self.clock.tick(60)

    def _update_bullets(self): #书上说为了整洁编个新方法
       #删除子弹，不然会占内存
        self.bullets.update()
        for bullet in self.bullets.copy():
                #copy相当于给子弹组拍照片，只用于循环遍历，不会删除copy组里的子弹
                if bullet.rect.top <= 0:
                    self.bullets.remove(bullet)
        self._check_bullet_alien_collisions() #操，少了个check，找半天

    def _check_bullet_alien_collisions(self):
        #检查是否有子弹击中了外星人
        #如果是，就删除相应的子弹和外星人
        collisions = pygame.sprite.groupcollide(
            self.bullets,self.aliens,True,True)

        if collisions:
            for aliens in collisions.values(): #这里的alien要加s，好坑
                self.stats.score += self.settings.alien_points * len(aliens)
            self.sb.prep_score()
            self.sb.check_high_score()

        if not self.aliens:
            #删除现有的子弹，并创建了一个新的舰队
            self.bullets.empty()
            self._create_fleet()
            self.settings.increase_speed()
            #提高等级
            self.stats.level += 1
            self.sb.prep_level()


    def _update_aliens(self):
        '''更新外星舰队中所有外星人的位置'''
        self._check_fleet_edges()
        self.aliens.update()

        #检测外星人和飞船之间的碰撞
        if pygame.sprite.spritecollideany(self.ship,self.aliens):
            self._ship_hit()

        #检查是否有外星人到了屏幕下面
        self._check_aliens_bottom()




    def _check_events(self):
        '''下划线代表这个方法只能在游戏内部用，不是特定语法，是程序员之间的约定'''
        '''响应按键和鼠标事件'''
        for event in pygame.event.get(): #get用来获取事件
                if event.type == pygame.QUIT: #像这种字母全大写的就是pygame里的事件，包括下面的。
                    sys.exit()
                elif event.type == pygame.KEYDOWN:
                    self._check_keydown_events(event)
                elif event.type == pygame.KEYUP:
                    self._check_keyup_events(event)
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    mouse_pos = pygame.mouse.get_pos()
                    self._check_play_button(mouse_pos)

    def _check_play_button(self,mouse_pos):
        '''单击Play按钮开始游戏'''
        button_clicked = self.play_button.rect.collidepoint(mouse_pos)
        if button_clicked and not self.game_active:
            #还原游戏设置
            self.settings.initialize_dynamic_settings()

            self.stats.reset_stats()
            self.sb.prep_score()
            self.sb.prep_level()
            self.sb.prep_ships()
            self.game_active = True

            #清空外星人列表和子弹列表
            self.bullets.empty()
            self.aliens.empty()

            #创建一个新的外星人舰队
            self._create_fleet()
            self.ship.center_ship()
            #隐藏光标
            pygame.mouse.set_visible(False)




    def _check_keydown_events(self,event):
        #响应按下
                    if event.key == pygame.K_RIGHT:
                        self.ship.moving_right = True
                    elif event.key == pygame.K_LEFT:
                        self.ship.moving_left = True
                    elif event.key == pygame.K_UP:
                        self.ship.moving_up = True
                    elif event.key == pygame.K_DOWN:
                        self.ship.moving_down = True
                    elif event.key == pygame.K_TAB:#我发现按了q之后游戏界面不会消失，但不能继续玩了,操，试了好多方法解决不了，操
                        #然后我上知乎寻求大佬帮助，大佬说不需要用q，用tab就可以了，我试了一下，发现真成了，知乎真是大佬云集
                        sys.exit()
                    elif event.key == pygame.K_SPACE:
                        self._fire_bullet() #按下空格,就是space

    def _check_keyup_events(self,event):
        #响应释放
                    if event.key == pygame.K_RIGHT:
                        self.ship.moving_right = False
                    elif event.key == pygame.K_LEFT:
                        self.ship.moving_left = False
                    elif event.key == pygame.K_UP:
                        self.ship.moving_up = False
                    elif event.key == pygame.K_DOWN:
                        self.ship.moving_down = False
                    #这下面的上下移动代码是我自己添的，不过一开始忘了ship.py里代码也要加

    def _fire_bullet(self):
        '''创建一颗子弹，让子弹加入编组bullets'''
        if len(self.bullets) < self.settings.bullets_allowed:
            #编组是pygame自带的工具，专门批量管理同一类物体
            new_bullet = Bullet(self)
            self.bullets.add(new_bullet) #add方法就类似append

    def _update_screen(self):
            #每次循环时都重绘屏幕
            #更新屏幕图像，并切换新屏幕
            self.screen.fill(self.settings.bg_color)#属于while循环，不是for的.操，不小心把bg后的下划线打成点了，找半天
            for bullet in self.bullets.sprites():
                bullet.draw_bullet()
            self.ship.blitme()
            self.aliens.draw(self.screen)
            self.sb.show_score() #显示得分
            #如果游戏处于非活动状态，就绘制Play按钮
            if not self.game_active:
                self.play_button.draw_button()
            #让最近绘制的屏幕可见
            pygame.display.flip()

    def _ship_hit(self):
        '''响应飞船和外星人的碰撞'''
        if self.stats.ship_left > 0:
            self.stats.ships_left -= 1
            self.sb.prep_ships()

            #清空外星人列表和子弹列表
            self.bullets.empty()
            self.aliens.empty()

            #创建一个新的外星舰队
            self._create_fleet()
            self.ship.center_ship()
            #暂停
            sleep(0.5)
        else:
            self.game_active = False
            pygame.mouse.set_visible(True)


    def _check_aliens_bottom(self):
        '''检查是否有外星人到达了屏幕下面'''
        for alien in self.aliens.sprites():
            if alien.rect.bottom >= self.settings.screen_height:
                #像飞船被撞到一样处理
                self._ship_hit()
                break





if __name__ == '__main__':
    #创建实例并运行游戏
      ai = AlienInvasion()
      ai.run_game()




