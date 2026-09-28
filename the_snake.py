from random import choice, randint
from typing import Optional

import pygame

# Типы для координат и цветов:
Position = tuple[int, int]
Color = tuple[int, int, int]

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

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

# Скорость движения змейки:
SPEED = 20

# Настройка игрового окна:
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pygame.display.set_caption('Змейка')

# Настройка времени:
clock = pygame.time.Clock()


class GameObject:
    """Базовый класс для игровых объектов."""

    def __init__(self, body_color: Optional[Color] = None) -> None:
        """Инициализирует базовые атрибуты объекта."""
        self.position: Position = (
            (GRID_WIDTH // 2) * GRID_SIZE,
            (GRID_HEIGHT // 2) * GRID_SIZE
        )
        self.body_color: Optional[Color] = body_color

    def draw(self) -> None:
        """Отрисовывает объект. Должен быть переопределён в потомках."""
        raise NotImplementedError(
            f'Метод draw() не реализован в {type(self).__name__}'
        )

    def draw_cell(
        self,
        position: Position,
        color: Optional[Color] = None,
        with_border: bool = True
    ) -> None:
        """Отрисовывает одну клетку сетки в заданной позиции."""
        rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, color or self.body_color, rect)
        if with_border:
            pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Apple(GameObject):
    """Класс яблока — объекта, который змейка должна съесть."""

    def __init__(
        self,
        body_color: Color = APPLE_COLOR,
        occupied_positions: Optional[list[Position]] = None
    ) -> None:
        """Инициализирует яблоко со случайной свободной позицией."""
        super().__init__(body_color)
        self.randomize_position(occupied_positions)

    def randomize_position(
        self,
        occupied_positions: Optional[list[Position]] = None
    ) -> None:
        """Устанавливает случайное положение яблока на свободной клетке."""
        occupied_positions = occupied_positions or []
        while True:
            self.position = (
                randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                randint(0, GRID_HEIGHT - 1) * GRID_SIZE
            )
            if self.position not in occupied_positions:
                break

    def draw(self) -> None:
        """Отрисовывает яблоко на игровой поверхности."""
        self.draw_cell(self.position)


class Snake(GameObject):
    """Класс змейки и её поведения."""

    def __init__(self, body_color: Color = SNAKE_COLOR) -> None:
        """Инициализирует змейку в начальном состоянии."""
        super().__init__(body_color)
        self.reset()

    def update_direction(self) -> None:
        """Обновляет направление движения змейки."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self) -> None:
        """Обновляет позицию змейки, добавляя новую голову и удаляя хвост."""
        head_x, head_y = self.get_head_position()
        dx, dy = self.direction
        new_head: Position = (
            (head_x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + dy * GRID_SIZE) % SCREEN_HEIGHT
        )
        self.positions.insert(0, new_head)

        if len(self.positions) > self.length:
            self.last = self.positions.pop()
        else:
            self.last = None

    def draw(self) -> None:
        """Отрисовывает змейку на экране, затирая след последнего сегмента."""
        for position in self.positions:
            self.draw_cell(position)

        if self.last:
            self.draw_cell(
                self.last,
                color=BOARD_BACKGROUND_COLOR,
                with_border=False
            )

    def get_head_position(self) -> Position:
        """Возвращает позицию головы змейки."""
        return self.positions[0]

    def reset(self) -> None:
        """Сбрасывает змейку в начальное состояние."""
        self.length: int = 1
        self.positions: list[Position] = [self.position]
        self.direction: tuple[int, int] = choice([UP, DOWN, LEFT, RIGHT])
        self.next_direction: Optional[tuple[int, int]] = None
        self.last: Optional[Position] = None


def handle_keys(snake: Snake) -> None:
    """Обрабатывает нажатия клавиш, меняя направление змейки."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and snake.direction != DOWN:
                snake.next_direction = UP
            elif event.key == pygame.K_DOWN and snake.direction != UP:
                snake.next_direction = DOWN
            elif event.key == pygame.K_LEFT and snake.direction != RIGHT:
                snake.next_direction = LEFT
            elif event.key == pygame.K_RIGHT and snake.direction != LEFT:
                snake.next_direction = RIGHT


def main() -> None:
    """Основной игровой цикл."""
    pygame.init()
    snake = Snake()
    apple = Apple(occupied_positions=snake.positions)

    while True:
        clock.tick(SPEED)
        handle_keys(snake)
        snake.update_direction()
        snake.move()

        if snake.get_head_position() == apple.position:
            snake.length += 1
            apple.randomize_position(snake.positions)

        if snake.get_head_position() in snake.positions[1:]:
            screen.fill(BOARD_BACKGROUND_COLOR)
            snake.reset()

        snake.draw()
        apple.draw()
        pygame.display.update()


if __name__ == '__main__':
    main()
