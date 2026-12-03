# 'pip install PySide6' tarvitaan 
import sys
import random
from PySide6.QtWidgets import QApplication, QGraphicsView, QGraphicsScene, QMenu
from PySide6.QtGui import QPainter, QPen, QBrush, QFont, QPixmap
from PySide6.QtCore import Qt, QTimer, QUrl
from PySide6.QtMultimedia import QMediaPlayer, QAudioOutput

# vakiot
CELL_SIZE = 20
GRID_WIDTH = 20
GRID_HEIGHT = 15

class SnakeGame(QGraphicsView):
    def __init__(self):
        super().__init__()

        self.setScene(QGraphicsScene(self))
        self.setRenderHint(QPainter.Antialiasing)
        self.setSceneRect(0, 0, CELL_SIZE * GRID_WIDTH, CELL_SIZE * GRID_HEIGHT)

        # Ladataan ja skaalataan pelin grafiikat valmiiksi
        self.bg_pixmap = QPixmap("tausta.png").scaled(GRID_WIDTH * CELL_SIZE, GRID_HEIGHT * CELL_SIZE)
        self.head_pixmap = QPixmap("pajeet.png").scaled(CELL_SIZE, CELL_SIZE)
        self.tail_pixmap = QPixmap("kakka.png").scaled(CELL_SIZE, CELL_SIZE)
        self.food_pixmap = QPixmap("food.png").scaled(CELL_SIZE, CELL_SIZE)
        self.curry_pixmap = QPixmap("curry.png").scaled(GRID_WIDTH * CELL_SIZE, GRID_HEIGHT * CELL_SIZE)

        # Alustetaan taustamusiikki
        self.player = QMediaPlayer(self)
        self.audio_output = QAudioOutput(self)
        self.player.setAudioOutput(self.audio_output)
        self.player.setSource(QUrl.fromLocalFile("taustamusa.mp3"))
        self.audio_output.setVolume(0.5)
        self.player.setLoops(QMediaPlayer.Infinite)

        # Alustetaan syömisääniefekti (nom.mp3)
        self.eat_player = QMediaPlayer(self)
        self.eat_audio_output = QAudioOutput(self)
        self.eat_player.setAudioOutput(self.eat_audio_output)
        self.eat_player.setSource(QUrl.fromLocalFile("nom.mp3"))
        self.eat_audio_output.setVolume(0.8)

        # Alustetaan kuoleman ääniefekti (dead.mp3)
        self.dead_player = QMediaPlayer(self)
        self.dead_audio_output = QAudioOutput(self)
        self.dead_player.setAudioOutput(self.dead_audio_output)
        self.dead_player.setSource(QUrl.fromLocalFile("dead.mp3"))
        self.dead_audio_output.setVolume(0.8)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_game)
        
         # starting game by button
        self.game_started = False
        self.init_screen()

    def init_screen(self):
        alku_pixmap = QPixmap("alku.png").scaled(GRID_WIDTH * CELL_SIZE, GRID_HEIGHT * CELL_SIZE)
        self.scene().addPixmap(alku_pixmap)

        start_text = self.scene().addText("Press any key to start", QFont("Arial", 18, QFont.Bold))
        start_text.setDefaultTextColor(Qt.yellow)
        text_width = start_text.boundingRect().width()
        text_x = (self.width() - text_width) / 5
        start_text.setPos(text_x, GRID_HEIGHT * CELL_SIZE / 2)

    def keyPressEvent(self, event):
        key = event.key()

        # starting game by button (ei voi aloittaa nuolinäppäimillä)
        if not self.game_started:
            if key not in (Qt.Key_Left, Qt.Key_Right, Qt.Key_Up, Qt.Key_Down):
                self.game_started = True
                self.scene().clear()
                self.start_game()
            return

        if key in (Qt.Key_Left, Qt.Key_Right, Qt.Key_Up, Qt.Key_Down):
            # päivitetään suunta vain jos se ei ole vastakkainen valitulle suunnalle
            if key == Qt.Key_Left and self.direction != Qt.Key_Right:
                self.direction = key
            elif key == Qt.Key_Right and self.direction != Qt.Key_Left:
                self.direction = key
            elif key == Qt.Key_Up and self.direction != Qt.Key_Down:
                self.direction = key
            elif key == Qt.Key_Down and self.direction != Qt.Key_Up:
                self.direction = key

    def spawn_food(self):
        while True:
            x = random.randint(0, GRID_WIDTH - 1)
            y = random.randint(0, GRID_HEIGHT - 1)
            if (x, y) not in self.snake:
                self.food = (x, y)
                break

    def game_over(self):
        self.timer.stop()
        self.player.stop()
        self.dead_player.setPosition(0)
        self.dead_player.play()
        self.game_started = False

        self.scene().clear()
        self.scene().addPixmap(self.curry_pixmap)

        # Game over text
        game_over_text = self.scene().addText("Game Over", QFont("Arial", 24, QFont.Bold))
        game_over_text.setDefaultTextColor(Qt.yellow)
        text_width = game_over_text.boundingRect().width()
        text_x = (self.width() - text_width) / 2
        game_over_text.setPos(text_x, GRID_HEIGHT * CELL_SIZE / 2)

    def update_game(self):
        head_x, head_y = self.snake[0]

        if self.direction == Qt.Key_Left:
            new_head = (head_x - 1, head_y)
        elif self.direction == Qt.Key_Right:
            new_head = (head_x + 1, head_y)
        elif self.direction == Qt.Key_Up:
            new_head = (head_x, head_y - 1)
        elif self.direction == Qt.Key_Down:
            new_head = (head_x, head_y + 1)
   


        # Tarkistetaan osuiko mato pelialueen reunaan tai itseensä
        new_x, new_y = new_head
        if (
            new_x < 0 or new_x >= GRID_WIDTH or
            new_y < 0 or new_y >= GRID_HEIGHT or
            new_head in self.snake
        ):
            self.game_over()
            return

        self.snake.insert(0, new_head)
        
        # Tarkistetaan osuiko pää ruokaan
        if new_head == self.food:
            self.eat_player.setPosition(0)
            self.eat_player.play()
            self.spawn_food()
            self.score += 1
            if self.score == self.level_limit:
                self.level_limit += 5
                self.timer_delay *= 0.9
                self.timer.setInterval(self.timer_delay)
        else:
            self.snake.pop()

        self.print_game()

    def print_game(self):
        self.scene().clear()

        # Piirretään pelin taustakuva
        self.scene().addPixmap(self.bg_pixmap)

        # Piirretään ruoka
        food_x, food_y = self.food
        food_item = self.scene().addPixmap(self.food_pixmap)
        food_item.setPos(food_x * CELL_SIZE, food_y * CELL_SIZE)

        # Piirretään mato: ensimmäinen osa (indeksi 0) on pää, loput ovat häntää
        for i, segment in enumerate(self.snake):
            x, y = segment
            if i == 0:
                item = self.scene().addPixmap(self.head_pixmap)
            else:
                item = self.scene().addPixmap(self.tail_pixmap)
            item.setPos(x * CELL_SIZE, y * CELL_SIZE)
        
    def start_game(self):
        self.direction = Qt.Key_Right
        self.snake = [(5, 5), (5, 6), (5, 7)]
        self.spawn_food()
        self.player.play()
        self.score = 0
        self.level_limit = 5
        self.timer_delay = 300
        self.timer.start(self.timer_delay)




def main():
    app = QApplication(sys.argv)
    game = SnakeGame()
    game.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
