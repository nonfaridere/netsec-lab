from pwn import xor

with open("expense-form.txt", "rb") as f:
    plaintext = f.read()

dizionario = {}
with open("daje.txt", "r") as f:
    for line in f:
        if not line.strip():
            continue
        num_hex, text = line.strip().split(" ", 1)
        num = int(num_hex, 16)
        dizionario.setdefault(num, []).append(bytes.fromhex(text))

C0, C1 = dizionario[0x0C]

P0trov = C0[48:-8]
P1trov = C1[48:-8]

found = xor(P0trov[:len(P1trov)], P1trov, plaintext[:len(P1trov)])
print(found.decode("utf-8"))