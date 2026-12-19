# Guitar Tuner
 
A real-time guitar tuner built in Python. It listens through your microphone, detects pitch with autocorrelation, and shows the nearest note plus how many cents sharp or flat you are in a simple PyQt5 window.
 
## Features
 
- Live pitch detection from microphone input
- Adjustable A4 reference pitch (400–480 Hz, default 440 Hz)
- Note name and cents deviation display (12-tone equal temperament, adjustable A4)
- Color-coded tuning feedback: green when in tune, red when sharp, orange when flat
- Moving-average smoothing for stable readings
- Noise gate to ignore quiet background audio
- CLI mode for raw frequency output
 
## Requirements
 
- Python 3.8+
- A working microphone
- [PyAudio](https://people.csail.mit.edu/hubert/pyaudio/) (may need PortAudio installed on your system)
 
## Installation
 
```bash
git clone https://github.com/arex6240/tuner_guitar.git
cd tuner_guitar
pip install numpy PyQt5 pyaudio
```
 
On Windows, if `pyaudio` fails to install, try:
 
```bash
pip install pipwin
pipwin install pyaudio
```
 
## Usage
 
Run the GUI from the `src` directory:
 
```bash
cd src
python ui.py
```
 
Set the A4 reference pitch if needed; the app remembers it for next time.
Pluck a string and watch the display. The tuner considers you in tune when you are within ±5 cents of the target note.
 
### CLI mode
 
To print detected frequencies in the terminal instead:
 
```bash
cd src
python tuner.py
```
 
Press `Ctrl+C` to stop.
 
### Choosing a microphone
 
By default, the app uses your system's default input device. To use a specific device, pass its index to `PitchDetector` in `ui.py` or `tuner.py`:
 
```python
detector = PitchDetector(device_index=1)
```
 
Run `python tuner.py` once to list available input devices and their indices.
 
## How it works
 
1. Audio is captured at 44.1 kHz in mono chunks of 4096 samples.
2. Samples pass through a noise gate and DC offset removal.
3. Autocorrelation finds the fundamental frequency, refined with parabolic interpolation.
4. Valid pitches are limited to 55–2500 Hz (guitar range).
5. The last five readings are averaged, then converted to a note name and cents offset.
 
## Project structure
 
```
tuner/
├── src/
│   ├── ui.py          # PyQt5 GUI (main entry point)
│   ├── tuner.py       # PitchDetector — audio capture and smoothing
│   ├── pitch_math.py  # Autocorrelation pitch detection
│   └── notes.py       # Frequency-to-note conversion utility
└── oldltunerlogic.py  # Original single-file prototype
```
 
## License
 
MIT
