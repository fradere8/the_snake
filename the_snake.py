from random import choice

import pygame

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

CENTER_POSITION = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвет фона - черный:
BOARD_BACKGROUND_COLOR = (0, 0, 0)

# Цвет границы ячейки
BORDER_COLOR = (93, 216, 228)

# Цвет яблока
APPLE_COLOR = (255, 0, 0)

# Цвет змейки
SNAKE_COLOR = (0, 255, 0)

# Цвет головы змейки
HEAD_COLOR = (0, 100, 0)

# Скорость движения змейки:
SPEED = 20

# Множество всех клеток поля
BOARD_CELLS = {
    (x * GRID_SIZE, y * GRID_SIZE)
    for x in range(GRID_WIDTH)
    for y in range(GRID_HEIGHT)
}

# Противоположные направления
OPPOSITE_DIR = {UP: DOWN, DOWN: UP, LEFT: RIGHT, RIGHT: LEFT}

# Соответствие клавиш направлениям движения
DIRECTION_KEYS = {
    pygame.K_UP: UP,
    pygame.K_w: UP,
    pygame.K_DOWN: DOWN,
    pygame.K_s: DOWN,
    pygame.K_LEFT: LEFT,
    pygame.K_a: LEFT,
    pygame.K_RIGHT: RIGHT,
    pygame.K_d: RIGHT,
}

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
pygame.display.set_caption('Змейка')
clock = pygame.time.Clock()


class GameObject:
    """Базовый класс для игровых объектов."""

    def __init__(self, body_color=BOARD_BACKGROUND_COLOR,
                 position=CENTER_POSITION):
        self.position = position
        self.body_color = body_color

    def draw(self):
        """Рисует объект на игровом поле."""

    def draw_cell(self, position, color):
        """Рисует клетку на игровом поле."""
        rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Apple(GameObject):
    """Яблоко, которое собирает змейка."""

    def __init__(self, snake_positions=()):
        super().__init__(
            position=self.randomize_position(snake_positions),
            body_color=APPLE_COLOR,
        )

    def randomize_position(self, snake_positions=()):
        """Возвращает случайную свободную клетку поля."""
        available_cells = BOARD_CELLS - set(snake_positions or [])
        if not available_cells:
            return CENTER_POSITION
        return choice(tuple(available_cells))

    def draw(self):
        """Отрисовывает яблоко в позиции объекта."""
        self.draw_cell(self.position, self.body_color)


class Snake(GameObject):
    """Змейка, управляемая игроком."""

    def __init__(
        self,
        length=1,
        positions=None,
        direction=None,
        last=None,
        next_direction=None,
        body_color=SNAKE_COLOR,
    ):
        super().__init__(
            position=CENTER_POSITION,
            body_color=body_color,
        )

        self.length = length
        self.positions = positions
        self.direction = direction
        self.last = last
        self.next_direction = next_direction

    def update_direction(self):
        """Обновляет направление движения змейки."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """Перемещает змейку в текущем направлении."""
        x, y = self.get_head_position()
        dx, dy = self.direction
        new_head = (
            (x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, new_head)
        if len(self.positions) > self.length:
            self.last = self.positions.pop()
        else:
            self.last = None

    def get_head_position(self):
        """Возвращает позицию головы змейки."""
        return self.positions[0]

    def reset(self):
        """Сбрасывает змейку в начальное состояние."""
        self.length = 1
        self.positions = [self.position]
        self.direction = choice([UP, DOWN, LEFT, RIGHT])
        self.next_direction = None
        self.last = None
        screen.fill(BOARD_BACKGROUND_COLOR)

    def draw(self):
        """Рисует голову и стирает ушедший хвост."""
        self.draw_cell(self.get_head_position(), HEAD_COLOR)

        if len(self.positions) > 1:
            self.draw_cell(self.positions[1], self.body_color)

        if self.last:
            last_rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)


def handle_keys(game_object):
    """Обрабатывает нажатия клавиш для управления объектом."""
    for event in pygame.event.get():
        if (
            event.type == pygame.QUIT
            or event.type == pygame.KEYDOWN
            and event.key == pygame.K_ESCAPE
        ):
            pygame.quit()
            raise SystemExit
        elif event.type == pygame.KEYDOWN:
            new_direction = DIRECTION_KEYS.get(event.key)
            if (
                new_direction
                and new_direction != OPPOSITE_DIR[game_object.direction]
            ):
                game_object.next_direction = new_direction


def main():
    """Запускает игру «Змейка»."""
    pygame.init()
    snake = Snake(
        1,
        [CENTER_POSITION],
        choice([UP, DOWN, LEFT, RIGHT]),
    )

    apple = Apple(snake_positions=snake.positions)
    best_score = 0

    while True:
        clock.tick(SPEED)
        handle_keys(snake)
        snake.update_direction()
        snake.move()
        if snake.get_head_position() == apple.position:
            snake.length += 1
            best_score = max(best_score, snake.length)
            pygame.display.set_caption(f'Рекордная длина: {best_score}')
            apple.position = apple.randomize_position(snake.positions)
        if (
            snake.length > 1
            and snake.get_head_position() in snake.positions[1:]
        ):
            snake.reset()
            apple.position = apple.randomize_position(snake.positions)
        snake.draw()
        apple.draw()
        pygame.display.update()


if __name__ == '__main__':
    main()
