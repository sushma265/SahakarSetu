export const fmtHlc = (wall: number, counter: number, dev: string) => {
  if (counter > 99999) throw new Error("HLC counter overflow");
  return `${String(wall).padStart(13, "0")}-${String(counter).padStart(5, "0")}-${dev}`;
};
export function parseHlc(s: string): [number, number, string] {
  const i = s.indexOf("-"), j = s.indexOf("-", i + 1);
  return [parseInt(s.slice(0, i), 10), parseInt(s.slice(i + 1, j), 10), s.slice(j + 1)];
}
export class HLC {
  wall = 0; counter = 0;
  constructor(public deviceId: string, last?: string | null) { if (last) { const [w, c] = parseHlc(last); this.wall = w; this.counter = c; } }
  send(nowMs: number = Date.now()): string {
    if (nowMs > this.wall) { this.wall = nowMs; this.counter = 0; } else this.counter++;
    return fmtHlc(this.wall, this.counter, this.deviceId);
  }
  recv(remote: string, nowMs: number = Date.now()): void {
    const [rw, rc] = parseHlc(remote);
    const w = Math.max(this.wall, rw, nowMs);
    let c: number;
    if (w === this.wall && w === rw) c = Math.max(this.counter, rc) + 1;
    else if (w === this.wall) c = this.counter + 1;
    else if (w === rw) c = rc + 1;
    else c = 0;
    this.wall = w; this.counter = c;
  }
  state(): string { return fmtHlc(this.wall, this.counter, this.deviceId); }
  toStr(): string { return this.state(); }

  static now(nodeId: string, lastHlc?: HLC | string): HLC {
    const lastStr = typeof lastHlc === 'string' ? lastHlc : lastHlc?.toStr();
    const instance = new HLC(nodeId, lastStr);
    instance.send();
    return instance;
  }
}
