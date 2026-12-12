
import numpy as np
import matplotlib.pyplot as plt
from scipy.io import wavfile
from scipy.signal import resample_poly
from pathlib import Path
from math import gcd

# File locations
audio_file = Path("Audio/file_example_WAV_10MG.wav")
pwl_file = Path("Ltspice/audio_message.txt")

# Read audio
fs, audio = wavfile.read(audio_file)

print("Original sampling frequency:", fs)
print("Original array shape:", audio.shape)

# Convert stereo to mono
if audio.ndim == 2:
    audio = audio.mean(axis=1)

# Convert to floating-point
audio = audio.astype(np.float64)

# Normalize audio to [-1, 1]
audio /= np.max(np.abs(audio))

# Resample to 8000 samples/second
target_fs = 8000

g = gcd(fs, target_fs)
audio = resample_poly(audio, target_fs // g, fs // g)

fs = target_fs

# Select a short audio segment for simulation
duration = 30 #30 seconds
N = int(duration * fs)

audio = audio[:N]

# Time vector
t = np.arange(len(audio)) / fs

# Generate PWL file
pwl_file.parent.mkdir(parents=True, exist_ok=True)

with open(pwl_file, "w") as f:
    for ti, sample in zip(t, audio):
        f.write(f"{ti:.10e} {sample:.8f}\n")

print("PWL file generated:", pwl_file)
print("Number of samples:", len(audio))
print("Duration:", len(audio) / fs)





from scipy.signal import welch, find_peaks

# ==========================================
# AUDIO MESSAGE BANDWIDTH ESTIMATION
# ==========================================

# Calculate Power Spectral Density
frequencies, psd = welch(
    audio,
    fs=fs,
    window="hann",
    nperseg=8192 if len(audio) >= 8192 else len(audio),
    noverlap=None,
    scaling="density"
)

# Convert PSD to dB
psd_db = 10 * np.log10(psd + 1e-20)

# ==========================================
# 1. 99% OCCUPIED BANDWIDTH
# ==========================================

df = frequencies[1] - frequencies[0]

total_power = np.sum(psd) * df
cumulative_power = np.cumsum(psd) * df

lower_index = np.searchsorted(
    cumulative_power, 0.005 * total_power
)

upper_index = np.searchsorted(
    cumulative_power, 0.995 * total_power
)

f_low = frequencies[lower_index]
f_high = frequencies[min(upper_index, len(frequencies)-1)]

occupied_bw = f_high - f_low

# ==========================================
# 2. -3 dB BANDWIDTH
# ==========================================

peak_index = np.argmax(psd)

threshold = psd[peak_index] / 2

left = peak_index
right = peak_index

while left > 0 and psd[left-1] >= threshold:
    left -= 1

while right < len(psd)-1 and psd[right+1] >= threshold:
    right += 1

f_3db_low = frequencies[left]
f_3db_high = frequencies[right]

bw_3db = f_3db_high - f_3db_low

# ==========================================
# PRINT RESULTS
# ==========================================

print("\n========== AUDIO BANDWIDTH REPORT ==========")

print(f"Sampling frequency: {fs} Hz")
print(f"Nyquist frequency: {fs/2} Hz")

print("\n99% Occupied bandwidth:")
print(f"Lower frequency: {f_low:.2f} Hz")
print(f"Upper frequency: {f_high:.2f} Hz")
print(f"Bandwidth: {occupied_bw:.2f} Hz")

print("\n-3 dB bandwidth around strongest peak:")
print(f"Lower frequency: {f_3db_low:.2f} Hz")
print(f"Upper frequency: {f_3db_high:.2f} Hz")
print(f"Bandwidth: {bw_3db:.2f} Hz")

print("============================================")

# ==========================================
# PLOT AUDIO SPECTRUM
# ==========================================

plt.figure(figsize=(12, 5))

plt.plot(frequencies, psd_db, label="Audio PSD")

plt.axvline(
    f_low, linestyle="--",
    label="99% lower frequency"
)

plt.axvline(
    f_high, linestyle="--",
    label="99% upper frequency"
)

plt.xlabel("Frequency (Hz)")
plt.ylabel("Power Spectral Density (dB/Hz)")
plt.title("Audio Message Frequency Spectrum")

plt.grid()
plt.legend()
plt.tight_layout()

plt.savefig("plots/audio_bandwidth.png")

# Plot original message
plt.figure(figsize=(12, 4))
plt.plot(t, audio)
plt.xlabel("Time (seconds)")
plt.ylabel("Amplitude")
plt.title("Audio Message Signal")
plt.grid()
plt.tight_layout()
plt.savefig("plots/audio_message.png")
plt.show()

