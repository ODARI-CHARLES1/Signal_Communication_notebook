


# DSB-SC Modulation and Bandwidth Estimation

This project implements a **Double Sideband Suppressed Carrier (DSB-SC) modulator** using a four-diode bridge circuit in LTspice.
![audio_message_plot](/plots/audio_bandwidth.png)
## Project Objectives

- Generate an audio message signal from a WAV file.
- Convert the audio into an LTspice PWL input.
- Modulate the message using a high-frequency carrier.
- Estimate the message bandwidth using Welch's Power Spectral Density (PSD) method.
- Determine the expected DSB-SC transmission bandwidth.
- Compare theoretical and simulated results.

## Bandwidth Estimation

The audio signal is resampled to 8 kHz, limiting its usable frequency range to below 4 kHz.

The 99% occupied bandwidth is estimated from the audio PSD.

For DSB-SC modulation:

\[
B_{DSB-SC}=2f_{m,\max}
\]

where \(f_{m,\max}\) is the highest significant message frequency.

The RF spectrum is centered around the carrier frequency, with upper and lower sidebands.

## Tools Used

- Python (NumPy, SciPy, Matplotlib)
- LTspice
- Four-diode ring modulator

## Expected Outcome

A simulated DSB-SC waveform and its corresponding frequency spectrum, with bandwidth estimates used to guide the design of the receiver bandpass filter.
