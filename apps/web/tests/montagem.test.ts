/**
 * Modo "Montar código" no front (REQ-049, REQ-050, REQ-051). Arquivo novo.
 * A tela só chama estas funções; a lógica de toque (adicionar, nova linha, indentar, desfazer,
 * limpar) é pura e fica em lib/montagem. O estado é opaco para os testes: eles só olham
 * `paraResposta` (o que seria enviado à API) e `blocosUsados` (o que sai da bandeja).
 */
import { afterEach, describe, expect, it, vi } from "vitest";
import { carregar, funcao } from "./contrato";

type M = unknown;
type Fn<A extends unknown[], R = M> = (...args: A) => R;

const req = "REQ-051";
const f = <A extends unknown[], R = M>(nome: string) => funcao<Fn<A, R>>("lib/montagem", nome, req);

async function api() {
  return {
    vazia: await f<[]>("montagemVazia"),
    adicionar: await f<[M, number]>("adicionarBloco"),
    novaLinha: await f<[M]>("novaLinha"),
    indentar: await f<[M, number]>("indentar"),
    desfazer: await f<[M]>("desfazer"),
    limpar: await f<[M]>("limpar"),
    resposta: await f<[M], number[][] | null>("paraResposta"),
    usados: await f<[M], number[]>("blocosUsados"),
  };
}

describe("REQ-051: montar só com toques", () => {
  it("começa vazia: nada a enviar e nenhum bloco usado", async () => {
    const a = await api();
    const m = a.vazia();
    expect(a.resposta(m)).toBeNull();
    expect(a.usados(m)).toEqual([]);
  });

  it("adicionar bloco monta a linha na ordem dos toques, com nível 0", async () => {
    const a = await api();
    let m = a.vazia();
    for (const i of [0, 1, 2, 3, 4]) m = a.adicionar(m, i);
    expect(a.resposta(m)).toEqual([[0, 0, 1, 2, 3, 4]]);
    expect([...a.usados(m)].sort()).toEqual([0, 1, 2, 3, 4]);
  });

  it("bloco já usado não entra de novo (cada bloco no máximo uma vez)", async () => {
    const a = await api();
    let m = a.adicionar(a.vazia(), 2);
    m = a.adicionar(m, 2);
    expect(a.resposta(m)).toEqual([[0, 2]]);
  });

  it("nova linha começa outra linha; as linhas saem na ordem", async () => {
    const a = await api();
    let m = a.adicionar(a.adicionar(a.vazia(), 0), 1);
    m = a.novaLinha(m);
    m = a.adicionar(m, 5);
    expect(a.resposta(m)).toEqual([[0, 0, 1], [0, 5]]);
  });

  it("nova linha repetida sobre linha vazia não cria linha vazia", async () => {
    const a = await api();
    let m = a.adicionar(a.vazia(), 0);
    m = a.novaLinha(a.novaLinha(a.novaLinha(m)));
    m = a.adicionar(m, 1);
    expect(a.resposta(m)).toEqual([[0, 0], [0, 1]]);
  });

  it("não passa de 6 linhas (limite de blocos.py)", async () => {
    const a = await api();
    let m = a.vazia();
    for (let i = 0; i < 10; i++) m = a.novaLinha(a.adicionar(m, i));
    expect(a.resposta(m)?.length).toBe(6);
  });

  it("indentar mexe na linha atual, de 0 a 3, sem passar dos limites", async () => {
    const a = await api();
    let m = a.adicionar(a.vazia(), 0);
    m = a.novaLinha(m);
    m = a.adicionar(m, 1);
    for (let k = 0; k < 5; k++) m = a.indentar(m, 1);
    expect(a.resposta(m)).toEqual([[0, 0], [3, 1]]);
    for (let k = 0; k < 5; k++) m = a.indentar(m, -1);
    expect(a.resposta(m)).toEqual([[0, 0], [0, 1]]);
    m = a.indentar(m, 1);
    expect(a.resposta(m)).toEqual([[0, 0], [1, 1]]);
  });

  it("indentar antes do primeiro bloco vale para a linha que vai ser montada", async () => {
    const a = await api();
    let m = a.indentar(a.vazia(), 1);
    m = a.adicionar(m, 4);
    expect(a.resposta(m)).toEqual([[1, 4]]);
  });

  it("desfazer volta o último toque, um de cada vez, até o início", async () => {
    const a = await api();
    let m = a.adicionar(a.vazia(), 0);
    m = a.novaLinha(m);
    m = a.adicionar(m, 1);
    m = a.indentar(m, 1);
    m = a.desfazer(m);
    expect(a.resposta(m)).toEqual([[0, 0], [0, 1]]); // desfez o indentar
    m = a.desfazer(m);
    expect(a.resposta(m)).toEqual([[0, 0]]); // desfez o bloco
    m = a.desfazer(m);
    m = a.desfazer(m);
    expect(a.resposta(m)).toBeNull();
    expect(a.usados(a.desfazer(m))).toEqual([]); // desfazer no início não quebra
  });

  it("desfazer devolve o bloco à bandeja", async () => {
    const a = await api();
    const m = a.desfazer(a.adicionar(a.vazia(), 3));
    expect(a.usados(m)).toEqual([]);
  });

  it("toque que não muda nada não gasta um desfazer", async () => {
    const a = await api();
    let m = a.adicionar(a.vazia(), 0);
    m = a.adicionar(m, 0); // repetido: ignorado
    m = a.novaLinha(a.novaLinha(m)); // a segunda é ignorada
    m = a.desfazer(m); // desfaz só a nova linha
    expect(a.resposta(m)).toEqual([[0, 0]]);
    m = a.desfazer(m);
    expect(a.resposta(m)).toBeNull();
  });

  it("limpar tira tudo de uma vez e o desfazer traz a montagem de volta", async () => {
    const a = await api();
    let m = a.adicionar(a.vazia(), 0);
    m = a.indentar(a.adicionar(a.novaLinha(m), 1), 1);
    const antes = a.resposta(m);
    m = a.limpar(m);
    expect(a.resposta(m)).toBeNull();
    expect(a.usados(m)).toEqual([]);
    expect(a.resposta(a.desfazer(m))).toEqual(antes);
  });

  it("a resposta tem só inteiros e nunca linha vazia (formato do REQ-049)", async () => {
    const a = await api();
    let m = a.indentar(a.vazia(), 1); // linha só com nível, sem bloco
    m = a.novaLinha(m);
    m = a.adicionar(m, 7);
    const r = a.resposta(m) as number[][];
    for (const linha of r) {
      expect(linha.length).toBeGreaterThanOrEqual(2);
      expect(linha.every((n) => Number.isInteger(n))).toBe(true);
    }
  });

  it("não muta o estado anterior", async () => {
    const a = await api();
    const m1 = a.adicionar(a.vazia(), 0);
    a.adicionar(m1, 1);
    expect(a.resposta(m1)).toEqual([[0, 0]]);
  });
});

describe("REQ-050: trilhas são os temas", () => {
  it("a lista de trilhas tem os 8 temas, cada um com nome para exibir", async () => {
    const mod = await carregar("lib/montagem", "REQ-050");
    const trilhas = mod.TRILHAS as { tema: string; nome: string }[];
    expect(trilhas.map((t) => t.tema)).toEqual([
      "variaveis", "condicionais", "lacos", "listas", "funcoes", "strings", "dicionarios", "erros",
    ]);
    expect(trilhas.every((t) => t.nome.length > 0)).toBe(true);
  });

  it("os níveis dizem o tamanho do que se monta", async () => {
    const mod = await carregar("lib/montagem", "REQ-050");
    const niveis = mod.NIVEIS_MONTAR as { nivel: string; nome: string; tamanho: string }[];
    expect(niveis.map((n) => n.nivel)).toEqual(["iniciante", "intermediario", "avancado"]);
    expect(niveis[0].tamanho).toMatch(/1 linha/);
    expect(niveis[1].tamanho).toMatch(/2 a 4 linhas/);
    expect(niveis[2].tamanho).toMatch(/5 a 6 linhas/);
  });
});

describe("REQ-049/REQ-050: chamadas à API do modo", () => {
  afterEach(() => vi.unstubAllGlobals());
  const json = (corpo: unknown, status = 200) =>
    new Response(JSON.stringify(corpo), { status, headers: { "content-type": "application/json" } });

  it("busca o exercício da trilha com tipo, tema e nível", async () => {
    const obter = await funcao<Fn<[string, string], Promise<unknown>>>("lib/api", "obterMontagem", "REQ-050");
    const fetchFalso = vi.fn().mockResolvedValue(json({ id: "x", opcoes: [] }));
    vi.stubGlobal("fetch", fetchFalso);
    await obter("lacos", "iniciante");
    const url = new URL(String(fetchFalso.mock.calls[0][0]));
    expect(url.pathname).toBe("/exercicios");
    expect(url.searchParams.get("tipo")).toBe("montar_blocos");
    expect(url.searchParams.get("tema")).toBe("lacos");
    expect(url.searchParams.get("nivel")).toBe("iniciante");
  });

  it("envia a montagem como linhas de inteiros e devolve linhas e dica", async () => {
    const enviar = await funcao<Fn<[string, number[][]], Promise<unknown>>>(
      "lib/api", "responderMontagem", "REQ-049");
    const retorno = { correta: false, explicacao: "e", linhas: [true, false], dica: "Confira a indentação desta linha." };
    const fetchFalso = vi.fn().mockResolvedValue(json(retorno));
    vi.stubGlobal("fetch", fetchFalso);
    const r = await enviar("11111111-1111-4111-8111-111111111111", [[0, 0, 1], [1, 2]]);
    const init = fetchFalso.mock.calls[0][1] as RequestInit;
    expect(String(fetchFalso.mock.calls[0][0])).toMatch(/\/respostas$/);
    expect(JSON.parse(String(init.body))).toEqual({
      exercicio_id: "11111111-1111-4111-8111-111111111111",
      resposta: [[0, 0, 1], [1, 2]],
    });
    expect(r).toEqual(retorno);
  });

  it("trilha sem exercício chega como ErroApi SEM_EXERCICIO, não como falha genérica", async () => {
    const obter = await funcao<Fn<[string, string], Promise<unknown>>>("lib/api", "obterMontagem", "REQ-050");
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(
      json({ code: "SEM_EXERCICIO", message: "Sem exercício." }, 404)));
    await expect(obter("erros", "avancado")).rejects.toMatchObject({ code: "SEM_EXERCICIO" });
  });
});
