import { ed25519 } from '@noble/curves/ed25519';

export function generateUUIDv7(): string {
  const timestampMs = Date.now();
  const hexTs = timestampMs.toString(16).padStart(12, '0');
  
  const randHex = Array.from({ length: 10 }, () =>
    Math.floor(Math.random() * 256).toString(16).padStart(2, '0')
  ).join('');

  const part1 = hexTs.slice(0, 8);
  const part2 = hexTs.slice(8, 12);
  const part3 = '7' + randHex.slice(0, 3);
  const variant = (8 + (Math.floor(Math.random() * 4))).toString(16);
  const part4 = variant + randHex.slice(3, 6);
  const part5 = randHex.slice(6, 18);

  return `${part1}-${part2}-${part3}-${part4}-${part5}`;
}

export function canonicalJSON(data: Record<string, any>): string {
  const sortKeys = (obj: any): any => {
    if (obj === null || typeof obj !== 'object') {
      return obj;
    }
    if (Array.isArray(obj)) {
      return obj.map(sortKeys);
    }
    const sorted: Record<string, any> = {};
    Object.keys(obj).sort().forEach(key => {
      sorted[key] = sortKeys(obj[key]);
    });
    return sorted;
  };
  return JSON.stringify(sortKeys(data));
}

export function bytesToHex(bytes: Uint8Array): string {
  return Array.from(bytes).map(b => b.toString(16).padStart(2, '0')).join('');
}

export function hexToBytes(hex: string): Uint8Array {
  const bytes = new Uint8Array(hex.length / 2);
  for (let i = 0; i < hex.length; i += 2) {
    bytes[i / 2] = parseInt(hex.substr(i, 2), 16);
  }
  return bytes;
}

export async function generateKeyPair(): Promise<{ privateKeyHex: string; publicKeyHex: string }> {
  const privKey = ed25519.utils.randomPrivateKey();
  const pubKey = ed25519.getPublicKey(privKey);
  return {
    privateKeyHex: bytesToHex(privKey),
    publicKeyHex: bytesToHex(pubKey)
  };
}

export async function signEventHex(eventDict: Record<string, any>, privateKeyHex: string): Promise<string> {
  const contentToSign: Record<string, any> = {};
  Object.keys(eventDict).forEach(k => {
    if (k !== 'sig') {
      contentToSign[k] = eventDict[k];
    }
  });

  const canonicalStr = canonicalJSON(contentToSign);
  const msgBytes = new TextEncoder().encode(canonicalStr);
  const sigBytes = ed25519.sign(msgBytes, hexToBytes(privateKeyHex));
  return bytesToHex(sigBytes);
}

export async function verifyEventHex(eventDict: Record<string, any>, publicKeyHex: string): Promise<boolean> {
  if (!eventDict.sig) return false;

  const contentToVerify: Record<string, any> = {};
  Object.keys(eventDict).forEach(k => {
    if (k !== 'sig') {
      contentToVerify[k] = eventDict[k];
    }
  });

  const canonicalStr = canonicalJSON(contentToVerify);
  const msgBytes = new TextEncoder().encode(canonicalStr);
  try {
    return ed25519.verify(hexToBytes(eventDict.sig), msgBytes, hexToBytes(publicKeyHex));
  } catch (e) {
    return false;
  }
}
