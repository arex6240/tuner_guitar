import math

def freq_to_note(freq, reference_a4=440.0):
    if freq <= 0: return None, 0.0
    if not math.isfinite(reference_a4) or reference_a4 <= 0:
        raise ValueError("reference_a4 must be positive and finite")
    c0 = reference_a4 * math.pow(2, -4.75)
    h = round(12 * math.log2(freq / c0))
    octave = h // 12
    n = h % 12
    note_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    note_str = f"{note_names[n]}{octave}"
    
    target_freq = c0 * math.pow(2, h / 12)
    cents = 1200 * math.log2(freq / target_freq)
    return note_str, cents

