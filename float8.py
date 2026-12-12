# float8.py - 8-bit floating-point module (Role C)

#If the exponent exceeds +3 during addition, add_float8 cannot compute the result.
class Float8Error(Exception) : 
    pass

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

#A function that takes a byte and converts it into a Python decimal number.
#Input: a one-byte input.
#Output: a decimal number.
def to_python_float(byte):
    sign,exponent,mantissa = decode(byte)
    result = 2**exponent*mantissa/16 #4-bit mantissa has an implicit point to its left, so divide by 16 2^4 and multiply by 2^exponent
    if result==0: #I added this if statement to prevent -0 — this is my design decision.
        return 0.0
    
    if sign==1:
        return -result
    return result 

#Adds two one-byte values.
#Input: Two bytes in floating-point format.
#Output: A byte in floating-point format representing the sum. Raises Float8Error if the exponent exceeds +3.
def add_float8(byte1,byte2):
    sign1,exp1,man1 = decode(byte1)
    sign2,exp2,man2 = decode(byte2)
    if  exp1>exp2:        #To add two numbers, they must have the same exponent.So the smaller mantissa is shifted.
        slide=exp1-exp2
        man2 = man2 >> slide
        exp=exp1
    else:
        slide=exp2-exp1
        man1 = man1 >> slide
        exp=exp2
    if sign1 == sign2: #Numbers with the same sign are added together.
        man = man1 + man2
        sign = sign1
    else:
        if man1 >= man2: #If they have different signs, subtract their values and keep the sign of the larger number.
            man = man1 - man2
            sign = sign1
        else:
            man = man2 - man1
            sign = sign2
    if man == 0: #If the result is 0, 0 is returned.
        return 0x00
    if man > 15:     #Shifts the mantissa right by 1 bit and increments the exponent by 1 to preserve value.
        man = man>>1
        exp=exp+1
    while man<8: #Left normalization is achieved by shifting the mantissa until its leftmost bit is 1.
        man = man << 1
        exp = exp-1
#If normalization pushes the 3-bit excess-4 exponent past +3 (to +4), a Float8Error is thrown instead of writing an invalid byte.
    if exp>3:        
        raise Float8Error("FLOAT OVERFLOW")
    if exp<-4:  #The number is too small to fit in the format, so we return 0.
        return 0x00
    return encode(sign,exp,man)

    