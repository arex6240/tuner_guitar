import sys
from PyQt5.QtWidgets import QApplication, QLabel, QWidget, QVBoxLayout, QDoubleSpinBox
from PyQt5.QtCore import Qt, QThread, QTimer, QSettings, pyqtSignal

from tuner import PitchDetector
from notes import freq_to_note

class AudioTunerThread(QThread):
    # Signal to update UI with note string and cents deviation
    pitch_detected = pyqtSignal(float)
    capture_error = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.running = True

    def run(self):
        detector = None
        try:
            detector = PitchDetector(device_index=None)
            detector.start()
        except Exception as exc:
            if detector is not None:
                detector.stop()
            self.capture_error.emit(str(exc))
            return

        try:
            while self.running:
                pitch = detector.get_pitch()
                if pitch is not None:
                    self.pitch_detected.emit(pitch)
        finally:
            detector.stop()

    def stop(self):
        self.running = False
        self.wait()

class TunerUI(QWidget):
    def __init__(self):
        super().__init__()

        self.capture_failed = False
        self.setWindowTitle("Guitar Tuner")
        self.resize(300, 200)

        self.note_label = QLabel("--")
        self.note_label.setAlignment(Qt.AlignCenter)
        self.note_label.setStyleSheet("font-size: 64px; font-weight: bold;")

        self.cents_label = QLabel("Waiting for input...")
        self.cents_label.setAlignment(Qt.AlignCenter)
        self.cents_label.setStyleSheet("font-size: 24px;")

        self.settings = QSettings("arex6240", "GuitarTuner")
        self.reference_pitch = QDoubleSpinBox()
        self.reference_pitch.setRange(400.0, 480.0)
        self.reference_pitch.setDecimals(1)
        self.reference_pitch.setSuffix(" Hz")
        try:
            saved_pitch = float(self.settings.value("reference_a4", 440.0))
            if not 400.0 <= saved_pitch <= 480.0:
                saved_pitch = 440.0
        except (TypeError, ValueError):
            saved_pitch = 440.0
        self.reference_pitch.setValue(saved_pitch)
        self.reference_pitch.setAccessibleName("A4 reference pitch")
        self.reference_pitch.valueChanged.connect(self.reference_pitch_changed)

        layout = QVBoxLayout()
        layout.addWidget(QLabel("A4 reference pitch"))
        layout.addWidget(self.reference_pitch)
        layout.addWidget(self.note_label)
        layout.addWidget(self.cents_label)

        self.setLayout(layout)

        self.clear_timer = QTimer(self)
        self.clear_timer.setSingleShot(True)
        self.clear_timer.timeout.connect(self.clear_display)

        # Start background tuner thread
        self.tuner_thread = AudioTunerThread()
        self.tuner_thread.pitch_detected.connect(self.update_display)
        self.tuner_thread.capture_error.connect(self.show_capture_error)
        self.tuner_thread.start()

    def show_capture_error(self, message):
        self.capture_failed = True
        self.clear_timer.stop()
        self.note_label.setText("--")
        self.note_label.setStyleSheet("font-size: 64px; font-weight: bold;")
        self.cents_label.setText("Microphone unavailable. Check your input device and permissions.")
        self.cents_label.setToolTip(message)
        self.cents_label.setWordWrap(True)

    def reference_pitch_changed(self, value):
        self.settings.setValue("reference_a4", value)
        self.clear_display()

    def update_display(self, pitch):
        note, cents = freq_to_note(pitch, self.reference_pitch.value())
        self.clear_timer.start(750)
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

    def clear_display(self):
        if self.capture_failed:
            return
        self.note_label.setText("--")
        self.note_label.setStyleSheet("font-size: 64px; font-weight: bold;")
        self.cents_label.setText("Waiting for input...")

    def closeEvent(self, event):
        self.tuner_thread.stop()
        event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TunerUI()
    window.show()
    sys.exit(app.exec_())