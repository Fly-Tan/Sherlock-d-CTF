#!/usr/bin/env python3
"""After the Tone — LSB spectrogram + AES-GCM receipt extraction."""
import wave, numpy as np
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

WAV = "line.wav"          # as shipped in this challenge folder


def lsb_bits(samples, channel):
    return (samples[:, channel] & 1).astype(np.uint8)


def byte_stream(bits, start_bit):
    """MSB-first bytes starting at an arbitrary bit offset."""
    payload = bits[start_bit:]
    nbytes = len(payload) // 8
    return np.packbits(payload[:nbytes * 8].reshape(-1, 8), axis=1, bitorder="big").tobytes()


def read_frame(bits, start_bit):
    b = byte_stream(bits, start_bit)
    length = int.from_bytes(b[:2], "big")
    frame = b[2:2 + length]
    return length, frame


def decrypt(frame, key):
    nonce, tag, ct = frame[:12], frame[-16:], frame[12:-16]
    return AESGCM(key).decrypt(nonce, ct + tag, None)


def main():
    w = wave.open(WAV)
    x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").reshape(-1, 2)

    # Left channel: visible spectrogram layer -> FRAME 84 / SERVICE-DESK-467
    length1, frame1 = read_frame(lsb_bits(x, 0), 84)
    public = decrypt(frame1, b"SERVICE-DESK-467")

    # Right channel: mirrored layer cancelled by L-R -> FRAME 8642 / RIVER-GLASS-8642
    length2, frame2 = read_frame(lsb_bits(x, 1), 8642)
    receipt = decrypt(frame2, b"RIVER-GLASS-8642")

    print(f"left frame length  = {length1}")
    print(public.decode())
    print(f"right frame length = {length2}")
    print(receipt.decode())


if __name__ == "__main__":
    main()
