import pyaudio
import numpy as np

NOTE_NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F',
              'F#', 'G', 'G#', 'A', 'A#', 'B']


# Constants
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 44100 # Standard sampling rate
CHUNK = 2048 # Number of samples per buffer

p = pyaudio.PyAudio()

# Start Stream
stream = p.open(format=FORMAT, channels=CHANNELS, rate=RATE,
                input=True, frames_per_buffer=CHUNK, input_device_index=4)

# List available input devices and print the selected one
print("\nAvailable audio input devices:")
for i in range(p.get_device_count()):
    info = p.get_device_info_by_index(i)
    if info.get('maxInputChannels', 0) > 0:
        print(f"  Index {i}: {info['name']}")

# Print the default input device
default_device_index = p.get_default_input_device_info()['index']
print(f"\nDefault input device index: {default_device_index}")
print(f"Using input device index: {stream._input_device_index if hasattr(stream, '_input_device_index') else 'default (see above)'}\n")

print("Listening... Pluck a string!")

# For smoothing: keep a buffer of recent pitches
from collections import deque
SMOOTHING_WINDOW = 5  # Number of frames to average
pitch_buffer = deque(maxlen=SMOOTHING_WINDOW)


try:
    while True:
        data = stream.read(CHUNK, exception_on_overflow=False)
        # Convert binary data to numpy array
        samples = np.frombuffer(data, dtype=np.int16).astype(np.float32)
        samples = samples - np.mean(samples)
        samples = samples * np.hanning(len(samples))

        # Noise gate: skip if signal is too quiet
        rms = np.sqrt(np.mean(np.square(samples)))
        NOISE_GATE_THRESHOLD = 250  # Adjust as needed
        if rms < NOISE_GATE_THRESHOLD:
            continue


        # Autocorrelation
        corr = np.correlate(samples, samples, mode='full')
        corr = corr[len(corr)//2:]

        # Find the first minimum (to skip the zero-lag peak)
        d = np.diff(corr)
        start = np.where(d > 0)[0]
        if len(start) == 0:
            continue
        start = start[0]

        # Find the next peak after the first minimum
        peak = np.argmax(corr[start:]) + start
        r = corr[peak]

        # Only consider strong peaks (signal present)
        if r > 1e6:
            pitch = RATE / peak
            if 55 < pitch <= 2500:
                pitch_buffer.append(pitch)
                if len(pitch_buffer) == SMOOTHING_WINDOW:
                    avg_pitch = sum(pitch_buffer) / SMOOTHING_WINDOW
                    print(f"Detected (smoothed): {avg_pitch:.2f} Hz")
            
except KeyboardInterrupt:
    print("Stopping...")
    stream.stop_stream()
    stream.close()
    p.terminate()

