#!/usr/bin/env python3

import sys
import time
from pwn import remote

def double_hex(s: str) -> str:
    # hex of hex of the bytes of s
    return s.encode().hex().encode().hex()

def recv_all_until_prompt(r, timeout=0.2):
    """Read available data from the socket and return decoded string."""
    out = b""
    # keep reading until timeout elapses with no data
    r.timeout = timeout
    try:
        while True:
            chunk = r.recv(timeout=timeout)
            if not chunk:
                break
            out += chunk
    except Exception:
        pass
    return out.decode(errors="ignore")

def main():
    if len(sys.argv) != 3:
        print("Usage: python3 solver.py <host> <port>")
        sys.exit(1)

    host = sys.argv[1]
    port = int(sys.argv[2])

    r = remote(host, port, timeout=10)

    try:
        # read initial banner/menu
        time.sleep(0.3)
        banner = recv_all_until_prompt(r, timeout=0.3)
        print(banner, end="")

        # choose Login (menu option 2 in challenge)
        r.sendline(b"2")
        time.sleep(0.15)
        print(recv_all_until_prompt(r), end="")

        # send username "admin"
        r.sendline(b"admin")
        time.sleep(0.15)
        print(recv_all_until_prompt(r), end="")

        # send DOUBLE_HEX password
        double = double_hex("admin")
        print(f"[+] Sending double-hex password (len {len(double)})")
        r.sendline(double.encode())
        # give server time to respond
        time.sleep(0.3)

        # read the rest (flag should appear)
        response = recv_all_until_prompt(r, timeout=1.0)
        print(response, end="")

        # if not seen, keep reading a little longer
        if "{" not in response:
            # try to read more until EOF / timeout
            more = recv_all_until_prompt(r, timeout=2.0)
            print(more, end="")

    finally:
        try:
            r.close()
        except:
            pass

if __name__ == "__main__":
    main()
