import numpy as np

def detect_pitch_autocorrelation(samples, rate, noise_gate_threshold=250):
    # Noise gate
    rms = np.sqrt(np.mean(np.square(samples)))
    if rms < noise_gate_threshold:
        return None
        
    # Remove DC offset 
    samples = samples - np.mean(samples)

    # Autocorrelation
    corr = np.correlate(samples, samples, mode='full')
    corr = corr[len(corr)//2:]

    d = np.diff(corr)
    start = np.where(d > 0)[0]
    if len(start) == 0:
        return None
    start = start[0]

    peak = np.argmax(corr[start:]) + start
    r = corr[peak]

    if r > 1e6:
        # Parabolic interpolation for better precision
        if 0 < peak < len(corr) - 1:
            y1 = corr[peak - 1]
            y2 = corr[peak]
            y3 = corr[peak + 1]
            denominator = y1 - 2 * y2 + y3
            if denominator != 0:
                fractional_offset = 0.5 * (y1 - y3) / denominator
            else:
                fractional_offset = 0.0
            true_peak = peak + fractional_offset
        else:
            true_peak = peak

        pitch = rate / true_peak
        if 55 < pitch <= 2500:
            return pitch
    return None

