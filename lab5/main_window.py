from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QFileDialog)
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput
from PyQt6.QtCore import Qt, QUrl

import sys
from pathlib import Path

from iter import SimpleIterator


class AudioPlayerWindow(QMainWindow):
    def __init__(self):
        '''
        создаёт окно, плеер, подключает сигналы к функциям
        '''
        super().__init__()

        self.setWindowTitle("Прослушивание аудиофайлов из annotation.csv")
        self.resize(600, 300)

        self.iterator = None

        self.audio_output = QAudioOutput()
        self.player = QMediaPlayer()
        self.player.setAudioOutput(self.audio_output)


        self.button_choose = QPushButton("Выбрать csv файл с аудиофайлами")
        self.button_next = QPushButton("Следующая композиция")
        self.button_play = QPushButton("Воспроизвести")
        self.label_name = QLabel("Название: ")
        self.label_duration = QLabel("Длительность: ")
        

        vertical_layout = QVBoxLayout()

        vertical_layout.addWidget(self.button_choose)
        vertical_layout.addWidget(self.label_name)
        vertical_layout.addWidget(self.label_duration)


        horizontal_layout = QHBoxLayout()

        horizontal_layout.addWidget(self.button_next)
        horizontal_layout.addWidget(self.button_play)


        vertical_layout.addLayout(horizontal_layout)


        container = QWidget()
        container.setLayout(vertical_layout)
        self.setCentralWidget(container)

  
        self.button_choose.clicked.connect(self.choose_annotation_file)
        self.button_next.clicked.connect(self.load_next_audio)
        self.button_play.clicked.connect(self.play_music)
        self.player.playbackStateChanged.connect(self.change_player_state)
        self.player.durationChanged.connect(self.update_duration_label)



    def choose_annotation_file(self):
        '''
        даёт пользователю выбрать csv файл со списком аудиофайлов
        '''
        path = QFileDialog.getOpenFileName(self, "Выбор аудиофайла", "", "CSV Files (*.csv)")[0]
        if path != "":
            try:
                self.iterator = SimpleIterator(Path(path))
                self.button_next.setEnabled(True)
                self.load_next_audio()
            except Exception as e:
                self.label_name.setText(f"Ошибка: {e}")


    def load_next_audio(self):
        '''
        загружает следующее аудио
        '''
        if self.iterator is None:
            self.label_name.setText("Пожалуйста выберите csv файл")
            self.label_duration.setText("")
            return

        try:
            path = next(self.iterator)

            self.player.stop()
            self.button_play.setText("Воспроизвести")

            self.player.setSource(QUrl.fromLocalFile(str(path)))

            self.label_name.setText(f"Название: {path.name}")
            self.label_duration.setText("Длительность: ...")

        except StopIteration:
            self.player.stop()
            self.label_name.setText("Композиции закончились. Спасибо, что выбираете нас ♡")
            self.label_duration.setText("")
            self.button_next.setEnabled(False)
            self.button_play.setEnabled(False)
        except Exception as e:
            self.label_name.setText(f"Ошибка: {e}")


    def update_duration_label(self, duration: int):
        '''
        обновляет длительность
        '''
        if duration == 0:
            self.label_duration.setText("Длительность: 0")
            return

        duration_sec = duration // 1000
        duration_min = duration_sec // 60
        remain_sec = duration_sec % 60
        self.label_duration.setText(f"Длительность: {duration_min}:{remain_sec:02}")

        self.button_play.setEnabled(True)


    def play_music(self):
        '''
        воспроизводит аудио файл
        '''
        if self.iterator is None:
            self.label_name.setText("Пожалуйста выберите csv файл")
            self.label_duration.setText("")
            return
        
        state = self.player.playbackState()

        if state == QMediaPlayer.PlaybackState.PlayingState:
            self.player.pause()
        else:
            self.player.play()


    def change_player_state(self, state):
        '''
        изменяет надпись на кнопке в зависимости от того, что происходит
        '''
        if state == QMediaPlayer.PlaybackState.StoppedState:
            self.button_play.setText("Воспроизвести")
        elif state == QMediaPlayer.PlaybackState.PlayingState:
            self.button_play.setText("Пауза")
        elif state == QMediaPlayer.PlaybackState.PausedState:
            self.button_play.setText("Продолжить")


def main():
    app = QApplication(sys.argv)
    window = AudioPlayerWindow()
    window.show()
    sys.exit(app.exec())
if __name__ == "__main__":
    main()
