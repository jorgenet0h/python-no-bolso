/** REQ-014: o aparelho gera um UUID v4 na primeira visita e o guarda localmente (sem cadastro, REQ-015). */
const CHAVE = "pnb_device_id";
const UUID_V4 = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;

let emMemoria: string | null = null; // só quando o localStorage está bloqueado

function novoUuid(): string {
  if (typeof crypto !== "undefined" && typeof crypto.randomUUID === "function") return crypto.randomUUID();
  const b = crypto.getRandomValues(new Uint8Array(16));
  b[6] = (b[6] & 0x0f) | 0x40;
  b[8] = (b[8] & 0x3f) | 0x80;
  const h = Array.from(b, (x) => x.toString(16).padStart(2, "0")).join("");
  return `${h.slice(0, 8)}-${h.slice(8, 12)}-${h.slice(12, 16)}-${h.slice(16, 20)}-${h.slice(20)}`;
}

export function obterDeviceId(): string {
  try {
    const guardado = localStorage.getItem(CHAVE);
    if (guardado && UUID_V4.test(guardado)) return guardado; // valor corrompido é descartado
    const id = novoUuid();
    localStorage.setItem(CHAVE, id);
    return id;
  } catch {
    emMemoria ??= novoUuid(); // storage indisponível: o app segue, o id vale só nesta sessão
    return emMemoria;
  }
}
