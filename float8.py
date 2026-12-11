# float8.py - 8-bit floating-point module (Role C)

# Splits a byte into sign, exponent, and mantissa.
# Input: An integer from 0 to 255 (8 bits / 1 byte)
# Output: (sign, exponent, mantissa); exponent is the actual value (from -4 to 3)
def decode(x):
    sign = x >> 7 # Drops the right 7 bits, leaving the leading bit
    exponent = ((x >> 4) & 0b111) - 4  # >> 4 drops the right 4 bits, & 0b111 clears upper bits, -4 for bias adjustment
    mantissa = x & 0b1111 # Keeps the right 4 bits, clears the left 4 bits
    return sign, exponent, mantissa

# Combines sign, exponent, and mantissa into a single byte.
# Input: sign (0 or 1), exponent (-4 to 3), mantissa (0 to 15)
# Output: An integer from 0 to 255 (8 bits / 1 byte)
def encode(sign,exponent,mantissa):
    sign = sign<<7 #Shifts the rightmost sign bit to the leftmost position.
    exponent = (exponent + 4)<<4 #Adds 4 to get the biased exponent and shifts left by 4.
    result = sign | exponent | mantissa #Combines the sign, exponent, and mantissa.
    return result