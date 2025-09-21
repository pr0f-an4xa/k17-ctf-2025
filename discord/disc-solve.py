data = ""

# Ubah ke latin-1
b = data.encode("latin-1")

# Dipetakan dengan 0x9E adalah 0 dan 0x9F adalah 1
binary = "".join("0" if x == 0x9E else "1" for x in b)

# Bagi per 8 bit
decoded = "".join(chr(int(binary[i:i+8], 2)) for i in range(0, len(binary), 8))

print(decoded)
