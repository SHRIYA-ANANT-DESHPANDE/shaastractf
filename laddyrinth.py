import socket, re, time

HOST, PORT = "34.14.161.157", 5002
OPP   = {'w':'s','s':'w','a':'d','d':'a'}
DELTA = {'w':(0,-1),'s':(0,1),'a':(-1,0),'d':(1,0)}
PROMPT = b"Move> "

def read_prompt(s):
    buf = b""
    while not buf.endswith(PROMPT):
        try:
            c = s.recv(4096)
        except socket.timeout:
            break
        if not c: break          # connection closed = probably dead
        buf += c
    return buf.decode(errors="ignore")

def connect():
    s = socket.create_connection((HOST, PORT), timeout=5)
    read_prompt(s)               # banner + "Start. (exits: 1)"
    return s

def step(s, m, ctx=""):
    s.sendall(m.encode() + b"\n")
    time.sleep(0.05)
    r = read_prompt(s)
    if "shaastra{" in r.lower():
        print("FLAG:", re.search(r"Shaastra\{[^}]*\}", r).group(0)); raise SystemExit
    if "Blocked by a wall" in r: return "wall", None
    mm = re.search(r"Moved\. \(exits: (\d+)\)", r)
    if mm: return "moved", int(mm.group(1))
    if "trapped" in r.lower():
        print(f"TRAP [{ctx}] move={m}")
        return "dead", None
    print("NEW RESPONSE:", repr(r))      # could be the exit or something new
    return "unknown", None

def replay(path):
    s = connect()
    for i, m in enumerate(path):
        kind, _ = step(s, m, ctx="REPLAY " + "".join(path[:i]))
        if kind != "moved":
            raise RuntimeError(f"replay diverged at {''.join(path[:i+1])}: {kind}")
    return s

def replay(path):
    s = connect()
    for m in path: step(s, m)
    return s

visited = {(0, 0)}
bad = set()

def dfs(s, pos, path, exits, came_from):
    found = 1 if came_from else 0          # the side we entered from is open
    for m in "wasd":
        if found >= exits: break
        if m == came_from: continue
        if (pos, m) in bad: continue
        nxt = (pos[0]+DELTA[m][0], pos[1]+DELTA[m][1])
        kind, n = step(s, m)
        if kind == "wall": continue
        if kind == "dead":
            bad.add((pos, m)); found += 1   # it's an opening, just a fatal one
            s.close(); s = replay(path); continue
        found += 1
        if nxt in visited:                   # loop: undo the move
            step(s, OPP[m]); continue
        visited.add(nxt)
        s = dfs(s, nxt, path + [m], n, OPP[m])
        step(s, OPP[m])                      # backtrack
    return s

s = connect()
dfs(s, (0, 0), [], 1, None)