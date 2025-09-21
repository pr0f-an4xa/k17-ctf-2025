from pwn import *

# --- IMPORTANT ---
# Replace with the actual host and port.
# If running locally, use the process line instead.
conn = remote('challenge.secso.cc', 7001) 
# conn = process(['python3', 'chall.py'])

# Function to compute Legendre symbol using Euler's Criterion
def legendre_symbol(a, p):
    return pow(a, (p - 1) // 2, p)

# --- CORRECTED SECTION ---
# Read until the end of the introductory message.
# The `\n\n` consumes the blank line after the text.
conn.recvuntil(b"special prize...\n\n")

# Now, read p and q, which are on the next two lines.
p = int(conn.recvline().strip())
q = int(conn.recvline().strip())

log.info(f"p = {p}")
log.info(f"q = {q}")

# Choose and send our numbers m0 and m1
m0 = 0
m1 = 1
conn.sendlineafter(b"How tall do you want the coin to be?> ", str(m0).encode())
conn.sendlineafter(b"How long do you want the coin to be?> ", str(m1).encode())

log.info(f"Sent m0 = {m0}, m1 = {m1}")

for i in range(50):
    log.info(f"--- Round {i+1}/50 ---")
    
    # Receive the generated number c
    line = conn.recvline().strip()
    try:
        c = int(line)
        log.info(f"Received c = {c}")
    except ValueError:
        log.warning(f"Unexpected line: {line.decode()}")
        print(conn.recvall().decode())
        break

    # Test our two hypotheses
    check_m0 = legendre_symbol(c - m0, p)
    check_m1 = legendre_symbol(c - m1, p)
    
    is_qr0 = (check_m0 == 1)
    is_qr1 = (check_m1 == 1)
    
    guess = ''
    if is_qr0 and not is_qr1:
        guess = 'H'
        log.success("Guessing 'H' (Certain)")
    elif is_qr1 and not is_qr0:
        guess = 'T'
        log.success("Guessing 'T' (Certain)")
    elif is_qr0 and is_qr1:
        guess = 'H'
        log.warning("Guessing 'H' (Ambiguous)")
    else:
        guess = 'H'
        log.error("Neither is a QR! Guessing 'H' as a fallback.")
        
    conn.sendlineafter(b"Heads or Tails! (H or T)> ", guess.encode())
    
    # Print the server's response
    response = conn.recvline()
    log.info(f"Server response: {response.decode().strip()}")
    conn.recvline()

log.info("Finished 50 rounds. Retrieving flag...")
print(conn.recvall().decode())