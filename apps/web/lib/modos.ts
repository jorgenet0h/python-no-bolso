/** Flag do modo "Montar código" (REQ-046). Desligada por padrão; é lida no build (NEXT_PUBLIC_*). */
export const MODO_BLOCOS_LIGADO = process.env.NEXT_PUBLIC_MODO_BLOCOS === "1";

export type Modo = "menu" | "praticar" | "montar";

/** Sem a flag não existe menu: o app abre direto em Praticar, como antes. */
export const modoInicial = (blocosLigado: boolean = MODO_BLOCOS_LIGADO): Modo =>
  blocosLigado ? "menu" : "praticar";
