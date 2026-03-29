#!/usr/bin/env python3
"""bitstream - Bit-level read/write stream for binary protocols."""
import sys

class BitWriter:
    def __init__(self):
        self.data = bytearray()
        self.buf = 0
        self.bits = 0
    def write(self, value, n_bits):
        for i in range(n_bits - 1, -1, -1):
            self.buf = (self.buf << 1) | ((value >> i) & 1)
            self.bits += 1
            if self.bits == 8:
                self.data.append(self.buf)
                self.buf = 0
                self.bits = 0
    def flush(self):
        if self.bits > 0:
            self.buf <<= (8 - self.bits)
            self.data.append(self.buf)
            pad = self.bits
            self.buf = 0
            self.bits = 0
            return pad
        return 8
    def to_bytes(self):
        return bytes(self.data)

class BitReader:
    def __init__(self, data):
        self.data = data
        self.pos = 0
        self.bit = 0
    def read(self, n_bits):
        result = 0
        for _ in range(n_bits):
            if self.pos >= len(self.data): raise EOFError
            byte = self.data[self.pos]
            bit_val = (byte >> (7 - self.bit)) & 1
            result = (result << 1) | bit_val
            self.bit += 1
            if self.bit == 8:
                self.bit = 0
                self.pos += 1
        return result

def test():
    w = BitWriter()
    w.write(0b101, 3)
    w.write(0b1100, 4)
    w.write(0b1, 1)
    valid_bits = w.flush()
    data = w.to_bytes()
    r = BitReader(data)
    assert r.read(3) == 0b101
    assert r.read(4) == 0b1100
    assert r.read(1) == 0b1
    w2 = BitWriter()
    w2.write(255, 8)
    w2.write(0, 8)
    w2.write(170, 8)  # 10101010
    w2.flush()
    r2 = BitReader(w2.to_bytes())
    assert r2.read(8) == 255
    assert r2.read(8) == 0
    assert r2.read(8) == 170
    print("bitstream: all tests passed")

if __name__ == "__main__":
    test() if "--test" in sys.argv else print("Usage: bitstream.py --test")
