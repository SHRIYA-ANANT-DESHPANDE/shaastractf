data = open("bananino", "rb").read()
T = data[0x2020:0x2020 + 11]
C = data[0x2040:0x2040 + 32]

def is_alnum(b):
    return (0x30 <= b <= 0x39) or (0x41 <= b <= 0x5a)

for k0 in range(0x20, 0x7f):
    k = [k0]
    ok = is_alnum(k0)
    for t in T:
        nxt = (t - 3 * k[-1]) & 0xFF
        if not is_alnum(nxt):
            ok = False
            break
        k.append(nxt)
    if ok:
        xs = 0
        for b in k:
            xs ^= b
        if xs == 0x09:
            key = bytes(k)
            reward = bytes(C[i] ^ key[i % 12] ^ ((7 * i) & 0xFF) for i in range(32))
            print(f"key={key.decode()}  reward={reward.decode()}")
