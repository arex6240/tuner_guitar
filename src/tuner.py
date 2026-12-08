import pyaudio
import numpy as np
from collections import deque
from pitch_math import detect_pitch_autocorrelation

class PitchDetector:
    def __init__(self, device_index=None):
        self.FORMAT = pyaudio.paInt16
        self.CHANNELS = 1
        self.RATE = 44100
        self.CHUNK = 4096  # Increased chunk size for better low-frequency resolution
        
        self.p = pyaudio.PyAudio()
        self.device_index = device_index
        self.stream = None
        
        self.SMOOTHING_WINDOW = 5
        self.pitch_buffer = deque(maxlen=self.SMOOTHING_WINDOW)
        self.NOISE_GATE_THRESHOLD = 250
        self.missed_pitches = 0
        self.MAX_MISSED_PITCHES = 3
        
    def list_devices(self):
        print("\nAvailable audio input devices:")
        for i in range(self.p.get_device_count()):
            info = self.p.get_device_info_by_index(i)
            if info.get('maxInputChannels', 0) > 0:
                print(f"  Index {i}: {info['name']}")
                
        default_idx = self.p.get_default_input_device_info()['index']
        print(f"\nDefault input device index: {default_idx}")

    def start(self):
        kwargs = {
            'format': self.FORMAT,
            'channels': self.CHANNELS,
            'rate': self.RATE,
            'input': True,
            'frames_per_buffer': self.CHUNK
        }
        if self.device_index is not None:
            kwargs['input_device_index'] = self.device_index
        self.stream = self.p.open(**kwargs)

    def get_pitch(self):
        if not self.stream:
            return None

        try:
            data = self.stream.read(self.CHUNK, exception_on_overflow=False)
            samples = np.frombuffer(data, dtype=np.int16).astype(np.float32)
            
            pitch = detect_pitch_autocorrelation(samples, self.RATE, self.NOISE_GATE_THRESHOLD)
            if pitch:
                self.missed_pitches = 0
                self.pitch_buffer.append(pitch)
                if len(self.pitch_buffer) == self.SMOOTHING_WINDOW:
                    return sum(self.pitch_buffer) / self.SMOOTHING_WINDOW
            else:
                self.missed_pitches += 1
                if self.missed_pitches >= self.MAX_MISSED_PITCHES:
                    self.pitch_buffer.clear()
            return None
        except Exception:
            return None

    def stop(self):
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
        self.p.terminate()

if __name__ == "__main__":
    detector = PitchDetector(device_index=None)
    detector.list_devices()
    print("\nListening... Pluck a string!")
    detector.start()
    
    try:
        while True:
            pitch = detector.get_pitch()
            if pitch is not None:
                print(f"Detected (smoothed): {pitch:.2f} Hz")
    except KeyboardInterrupt:
        print("Stopping...")
        detector.stop()

