/**
 * Modo "Montar código" (REQ-050, REQ-051). Lógica pura de toque: nada de rede, nada de React.
 * A montagem é imutável: cada função devolve um estado novo. `pilha` guarda os estados anteriores
 * para o desfazer; toque que não muda nada não entra nela.
 */

export const MAX_LINHAS = 6; // mesmo limite de apps/api/app/blocos.py
export const MAX_NIVEL = 3;

export type Linha = { nivel: number; blocos: number[] };
export type Montagem = { linhas: Linha[]; pilha: Linha[][] };

// Trilha = tema (REQ-050). A ordem é a dos enums da SPEC.
export const TRILHAS = [
  { tema: "variaveis", nome: "Variáveis" },
  { tema: "condicionais", nome: "Condicionais" },
  { tema: "lacos", nome: "Laços" },
  { tema: "listas", nome: "Listas" },
  { tema: "funcoes", nome: "Funções" },
  { tema: "strings", nome: "Strings" },
  { tema: "dicionarios", nome: "Dicionários" },
  { tema: "erros", nome: "Erros" },
] as const;

// O nível define o tamanho do que se monta (REQ-050).
export const NIVEIS_MONTAR = [
  { nivel: "iniciante", nome: "Iniciante", tamanho: "1 linha" },
  { nivel: "intermediario", nome: "Intermediário", tamanho: "2 a 4 linhas, com indentação" },
  { nivel: "avancado", nome: "Avançado", tamanho: "5 a 6 linhas, programa curto" },
] as const;

const linhaVazia = (): Linha => ({ nivel: 0, blocos: [] });

export const montagemVazia = (): Montagem => ({ linhas: [linhaVazia()], pilha: [] });

/** Troca as linhas guardando o estado anterior para o desfazer. */
function mudar(m: Montagem, linhas: Linha[]): Montagem {
  return { linhas, pilha: [...m.pilha, m.linhas] };
}

const atual = (m: Montagem) => m.linhas.length - 1;

export const blocosUsados = (m: Montagem): number[] => m.linhas.flatMap((l) => l.blocos);

/** Põe o bloco no fim da linha atual. Bloco já usado é ignorado (cada um vale uma vez). */
export function adicionarBloco(m: Montagem, bloco: number): Montagem {
  if (blocosUsados(m).includes(bloco)) return m;
  const k = atual(m);
  return mudar(m, m.linhas.map((l, i) => (i === k ? { ...l, blocos: [...l.blocos, bloco] } : l)));
}

/** Começa outra linha. Sem linha vazia no meio e no máximo MAX_LINHAS. */
export function novaLinha(m: Montagem): Montagem {
  if (m.linhas[atual(m)].blocos.length === 0 || m.linhas.length >= MAX_LINHAS) return m;
  return mudar(m, [...m.linhas, linhaVazia()]);
}

/** Muda o nível da linha atual em `delta`, de 0 a MAX_NIVEL. */
export function indentar(m: Montagem, delta: number): Montagem {
  const k = atual(m);
  const nivel = Math.min(MAX_NIVEL, Math.max(0, m.linhas[k].nivel + delta));
  if (nivel === m.linhas[k].nivel) return m;
  return mudar(m, m.linhas.map((l, i) => (i === k ? { ...l, nivel } : l)));
}

/** Volta ao estado anterior; no início não faz nada. */
export function desfazer(m: Montagem): Montagem {
  if (m.pilha.length === 0) return m;
  return { linhas: m.pilha[m.pilha.length - 1], pilha: m.pilha.slice(0, -1) };
}

/** Tira tudo. Conta como um toque: o desfazer traz a montagem de volta. */
export function limpar(m: Montagem): Montagem {
  if (m.linhas.length === 1 && m.linhas[0].blocos.length === 0 && m.linhas[0].nivel === 0) return m;
  return mudar(m, [linhaVazia()]);
}

/** O que a API recebe: linhas `[nível, bloco, ...]` só com inteiros; sem linha vazia. Nada a enviar = null. */
export function paraResposta(m: Montagem): number[][] | null {
  const linhas = m.linhas.filter((l) => l.blocos.length > 0).map((l) => [l.nivel, ...l.blocos]);
  return linhas.length > 0 ? linhas : null;
}
