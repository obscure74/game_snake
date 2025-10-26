import sys
from random import randint

import pygame as pg

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Начальная позиция:
START_POSITION = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвета
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
CYAN = (93, 216, 228)

# Цвета объектов:
BOARD_BACKGROUND_COLOR = BLACK  # Цвет фона игрового поля
APPLE_COLOR = RED               # Цвет яблока
SNAKE_COLOR = GREEN             # Цвет змейки
BORDER_COLOR = CYAN             # Цвет рамки ячеек

# Скорость движения змейки:
SPEED = 20

# Настройка игрового окна:
screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pg.display.set_caption('Змейка')

# Настройка времени:
clock = pg.time.Clock()


class GameObject:
    """Базовый класс для всех объектов в игре."""

    def __init__(self, position=START_POSITION, body_color=None):
        self.position = position
        self.body_color = body_color

    def draw_cell(self, position, color=None, border_color=BORDER_COLOR):
        """Отрисовывает ячейку на поле."""
        color = color or self.body_color
        rect = pg.Rect(position, (GRID_SIZE, GRID_SIZE))
        pg.draw.rect(screen, color, rect)
        pg.draw.rect(screen, border_color, rect, 1)

    def draw(self):
        """Абстрактный метод отрисовки."""


class Apple(GameObject):
    """Класс яблока."""

    def __init__(self, body_color=APPLE_COLOR, occupied_positions=None):
        super().__init__(body_color=body_color)
        self.randomize_position(occupied_positions)

    def randomize_position(self, occupied_positions=None):
        """Устанавливает случайную позицию для яблока."""
        if occupied_positions is None:
            occupied_positions = []

        while True:
            self.position = (
                randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                randint(0, GRID_HEIGHT - 1) * GRID_SIZE
            )
            if self.position not in occupied_positions:
                break

    def draw(self):
        """Отрисовывает яблоко на поле."""
        self.draw_cell(self.position)


class Snake(GameObject):
    """Класс для змейки."""

    def __init__(self, body_color=SNAKE_COLOR):
        super().__init__(body_color=body_color)
        self.reset()

    def reset(self):
        """Сбрасывает змейку в начальное состояние старта."""
        self.positions = [self.position]
        self.direction = RIGHT
        self.last = None
        self.length = 1
        self.growth_pending = 0

    def update_direction(self, new_direction):
        """Обновляет направление движения змейки."""
        if (new_direction[0] * -1, new_direction[1] * -1) != self.direction:
            self.direction = new_direction

    def get_head_position(self):
        """Возвращает позицию головы змейки."""
        return self.positions[0]

    def move(self):
        """Двигает змейку вперед."""
        head_x, head_y = self.get_head_position()
        dir_x, dir_y = self.direction

        # Вычисляем новую позицию головы с учетом телепортации через стены
        new_x = (head_x + (dir_x * GRID_SIZE)) % SCREEN_WIDTH
        new_y = (head_y + (dir_y * GRID_SIZE)) % SCREEN_HEIGHT
        new_position = (new_x, new_y)

        # Сохраняем последнюю позицию для затирания
        self.last = self.positions[-1] if len(self.positions) > 1 else None

        # Добавляем новую голову
        self.positions.insert(0, new_position)

        # Управление ростом змейки
        if self.growth_pending > 0:
            # Если есть рост, не удаляем хвост и уменьшаем счетчик
            self.growth_pending -= 1
        else:
            # Если роста нет, удаляем хвост
            if len(self.positions) > self.length:
                self.positions.pop()

    def grow(self):
        """Увеличивает длину змейки."""
        self.length += 1
        self.growth_pending += 1

    def check_self_collision(self):
        """Проверяет столкновение змейки с собой."""
        head_position = self.get_head_position()
        # Проверяем все позиции, начиная с 4-го элемента (индекс 3)
        return head_position in self.positions[4:]

    def draw(self):
        """Отрисовывает змейку на экране."""
        # Отрисовка тела змейки
        for position in self.positions[1:]:
            self.draw_cell(position)

        # Отрисовка головы змейки
        head_position = self.get_head_position()
        self.draw_cell(head_position)

        # Затирание последнего сегмента
        if self.last:
            self.draw_cell(
                self.last, BOARD_BACKGROUND_COLOR, BOARD_BACKGROUND_COLOR
            )


def handle_keys(game_object):
    """Обрабатывает нажатия клавиш для управления змейкой."""
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            sys.exit()
        elif event.type == pg.KEYDOWN:
            if event.key == pg.K_ESCAPE:
                pg.quit()
                sys.exit()
            elif event.key == pg.K_UP:
                game_object.update_direction(UP)
            elif event.key == pg.K_DOWN:
                game_object.update_direction(DOWN)
            elif event.key == pg.K_LEFT:
                game_object.update_direction(LEFT)
            elif event.key == pg.K_RIGHT:
                game_object.update_direction(RIGHT)


def main():
    """Главная функция игры."""
    # Инициализация PyGame:
    pg.init()

    # Создание экземпляров классов
    snake = Snake()
    apple = Apple(occupied_positions=snake.positions)

    while True:
        clock.tick(SPEED)
        handle_keys(snake)
        snake.move()

        # Проверка съедания яблока
        if snake.get_head_position() == apple.position:
            snake.grow()
            apple.randomize_position(snake.positions)
        # Проверка столкновения с собой
        elif snake.check_self_collision():
            snake.reset()
            apple.randomize_position(snake.positions)

        # Отрисовка
        screen.fill(BOARD_BACKGROUND_COLOR)
        apple.draw()
        snake.draw()
        pg.display.update()


if __name__ == '__main__':
    main()
