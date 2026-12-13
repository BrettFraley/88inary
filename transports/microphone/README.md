# Microphone and Line Input

Future adapter for live acoustic or electrical audio input.

The design should distinguish capture from decoding. A real-time audio callback should do minimal work and hand samples to a processing loop or worker. Microphone input is optional; direct line input and other signal sources should remain possible.
