import sys
import math
from PyQt5.QtWidgets import QApplication, QLabel, QWidget, QVBoxLayout
from PyQt5.QtCore import Qt, QThread, pyqtSignal

from tuner import PitchDetector

class AudioTunerThread(QThread):
    # Signal to update UI with note string and cents deviation
    pitch_detected = pyqtSignal(str, float)

    def __init__(self):
        super().__init__()
        self.running = True
        self.note_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']

    def freq_to_note(self, freq):
        if freq <= 0: return None, 0.0
        A4 = 440.0
        c0 = A4 * math.pow(2, -4.75)
        h = round(12 * math.log2(freq / c0))
        octave = h // 12
        n = h % 12
        note_str = f"{self.note_names[n]}{octave}"
        
        target_freq = c0 * math.pow(2, h / 12)
        cents = 1200 * math.log2(freq / target_freq)
        return note_str, cents

    def run(self):
        detector = PitchDetector(device_index=None)
        detector.start()

        while self.running:
            pitch = detector.get_pitch()
            if pitch is not None:
                note_str, cents = self.freq_to_note(pitch)
                self.pitch_detected.emit(note_str, cents)

        detector.stop()

    def stop(self):
        self.running = False
        self.wait()

class TunerUI(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Guitar Tuner")
        self.resize(300, 200)

        self.note_label = QLabel("--")
        self.note_label.setAlignment(Qt.AlignCenter)
        self.note_label.setStyleSheet("font-size: 64px; font-weight: bold;")

        self.cents_label = QLabel("Waiting for input...")
        self.cents_label.setAlignment(Qt.AlignCenter)
        self.cents_label.setStyleSheet("font-size: 24px;")

        layout = QVBoxLayout()
        layout.addWidget(self.note_label)
        layout.addWidget(self.cents_label)

        self.setLayout(layout)

        # Start background tuner thread
        self.tuner_thread = AudioTunerThread()
        self.tuner_thread.pitch_detected.connect(self.update_display)
        self.tuner_thread.start()

    def update_display(self, note, cents):
        self.note_label.setText(note)
        
        # Color based on tuning accuracy (+/- 5 cents is considered in tune)
        if abs(cents) < 5:
            color = "green"
            tuning_text = "In Tune!"
        elif cents > 0:
            color = "red"
            tuning_text = f"Sharp by {abs(cents):.1f} cents"
        else:
            color = "orange"
            tuning_text = f"Flat by {abs(cents):.1f} cents"
            
        self.note_label.setStyleSheet(f"font-size: 64px; font-weight: bold; color: {color};")
        self.cents_label.setText(tuning_text)

    def closeEvent(self, event):
        self.tuner_thread.stop()
        event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TunerUI()
    window.show()
    sys.exit(app.exec_())