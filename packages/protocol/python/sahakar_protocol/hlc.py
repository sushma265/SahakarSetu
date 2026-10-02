import time

MAX_COUNTER = 99999

def fmt_hlc(wall: int, counter: int, device_id: str) -> str:
    if counter > MAX_COUNTER:
        raise OverflowError("HLC counter overflow")
    return f"{wall:013d}-{counter:05d}-{device_id}"

def parse_hlc(s: str):
    wall, counter, dev = s.split("-", 2)
    return int(wall), int(counter), dev

class HLC:
    """Hybrid logical clock. String form sorts lexicographically == causal/physical order,
    with device_id as the final deterministic tie-break."""
    def __init__(self, device_id: str, last: str | None = None):
        self.device_id = device_id
        self.wall = 0
        self.counter = 0
        if last:
            w, c, _ = parse_hlc(last)
            self.wall, self.counter = w, c

    def send(self, now_ms: int | None = None) -> str:
        pt = int(time.time() * 1000) if now_ms is None else now_ms
        if pt > self.wall:
            self.wall, self.counter = pt, 0
        else:
            self.counter += 1
        return fmt_hlc(self.wall, self.counter, self.device_id)

    def recv(self, remote: str, now_ms: int | None = None) -> None:
        pt = int(time.time() * 1000) if now_ms is None else now_ms
        rw, rc, _ = parse_hlc(remote)
        w = max(self.wall, rw, pt)
        if w == self.wall and w == rw:
            c = max(self.counter, rc) + 1
        elif w == self.wall:
            c = self.counter + 1
        elif w == rw:
            c = rc + 1
        else:
            c = 0
        self.wall, self.counter = w, c
