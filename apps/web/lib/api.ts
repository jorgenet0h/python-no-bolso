/** Cliente da API. Erros sempre chegam como {code, message}; falha de rede vira SEM_CONEXAO (REQ-017). */
import { obterDeviceId } from "./device-id";

const BASE = (process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000").replace(/\/$/, "");

export class ErroApi extends Error {
  code: string;
  constructor(code: string, message: string) {
    super(message);
    this.code = code;
  }
}

export async function chamarApi<T = unknown>(caminho: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  headers.set("X-Device-Id", obterDeviceId());
  if (init.body !== undefined && !headers.has("Content-Type")) headers.set("Content-Type", "application/json");
  let resp: Response;
  try {
    resp = await fetch(`${BASE}${caminho}`, { ...init, headers, credentials: "omit" });
  } catch {
    throw new ErroApi("SEM_CONEXAO", "Sem conexão. Verifique a internet e tente de novo.");
  }
  let corpo: unknown = null;
  try {
    corpo = await resp.json();
  } catch {
    /* corpo vazio ou não JSON */
  }
  if (!resp.ok) {
    const e = (corpo ?? {}) as { code?: string; message?: string };
    throw new ErroApi(e.code ?? "ERRO_INTERNO", e.message ?? "Algo deu errado. Tente de novo.");
  }
  return corpo as T;
}

export type Exercicio = {
  id: string;
  tipo: string;
  nivel: string;
  tema: string;
  enunciado: string;
  codigo: string | null; // nulo em montar_blocos: ali `codigo` seria a solução
  opcoes: string[];
};
export type Progresso = {
  total_acertos: number;
  taxa_por_tipo: Record<string, number>;
  sequencia_dias: number;
};

export const TIPOS: Record<string, string> = {
  prever_saida: "Prever a saída",
  completar_lacuna: "Completar a lacuna",
  ordenar_linhas: "Ordenar as linhas",
  achar_bug: "Achar o bug",
};

export const obterExercicio = (tipo?: string) =>
  chamarApi<Exercicio>(`/exercicios${tipo ? `?tipo=${encodeURIComponent(tipo)}` : ""}`);
export const responder = (exercicio_id: string, resposta: unknown[]) =>
  chamarApi<{ correta: boolean; explicacao: string }>("/respostas", {
    method: "POST",
    body: JSON.stringify({ exercicio_id, resposta }),
  });
// Modo "Montar código": o exercício vem com `opcoes` = blocos e sem a solução (REQ-004).
export const obterMontagem = (tema: string, nivel: string) =>
  chamarApi<Exercicio>(`/exercicios?${new URLSearchParams({ tipo: "montar_blocos", tema, nivel })}`);
// Quais trilhas (tema + nível) têm exercício hoje (REQ-052).
export type TrilhaDisponivel = { tema: string; nivel: string; total: number };
export const obterTrilhas = () => chamarApi<{ trilhas: TrilhaDisponivel[] }>("/trilhas").then((r) => r.trilhas);
export type ResultadoMontagem = {
  correta: boolean;
  explicacao: string;
  linhas: boolean[]; // um por linha enviada
  dica: string | null; // sobre a primeira linha errada (REQ-049)
};
export const responderMontagem = (exercicio_id: string, resposta: number[][]) =>
  chamarApi<ResultadoMontagem>("/respostas", {
    method: "POST",
    body: JSON.stringify({ exercicio_id, resposta }),
  });
export const explicarErro = (exercicio_id: string, resposta: unknown[]) =>
  chamarApi<{ explicacao: string }>("/explicacoes", {
    method: "POST",
    body: JSON.stringify({ exercicio_id, resposta }),
  });
export const obterProgresso = () => chamarApi<Progresso>("/progresso");
