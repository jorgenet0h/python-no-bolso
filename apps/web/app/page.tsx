"use client";

import { useEffect, useState } from "react";
import {
  ErroApi,
  TIPOS,
  explicarErro,
  obterExercicio,
  obterProgresso,
  responder,
  type Exercicio,
  type Progresso,
} from "../lib/api";
import { obterDeviceId } from "../lib/device-id";
import { MODO_BLOCOS_LIGADO, modoInicial, type Modo } from "../lib/modos";
import Cobra from "./cobra";
import MontarCodigo from "./montar-codigo";

type Tela = "inicio" | "exercicio" | "progresso";
type Par = [number, number]; // [índice da linha, nível de indentação 0 a 3]
type Resultado = { correta: boolean; explicacao: string };

export default function Home() {
  const [tela, setTela] = useState<Tela>("inicio");
  const [modo, setModo] = useState<Modo>(modoInicial());
  const [tipo, setTipo] = useState<string | undefined>(undefined);
  const [ex, setEx] = useState<Exercicio | null>(null);
  const [escolha, setEscolha] = useState<number | null>(null);
  const [montagem, setMontagem] = useState<Par[]>([]);
  const [resultado, setResultado] = useState<Resultado | null>(null);
  const [progresso, setProgresso] = useState<Progresso | null>(null);
  const [erro, setErro] = useState<ErroApi | null>(null);
  const [ocupado, setOcupado] = useState(false);
  const [repetir, setRepetir] = useState<(() => Promise<void>) | null>(null);

  useEffect(() => {
    obterDeviceId(); // REQ-014: o aparelho ganha o id ao abrir o app, antes de qualquer chamada
  }, []);

  // Toda chamada passa por aqui: erro vira mensagem amigável e a ação fica guardada para "tentar de novo".
  async function executar(acao: () => Promise<void>) {
    setOcupado(true);
    setErro(null);
    try {
      await acao();
      setRepetir(null);
    } catch (e) {
      setErro(e instanceof ErroApi ? e : new ErroApi("ERRO_INTERNO", "Algo deu errado. Tente de novo."));
      setRepetir(() => () => executar(acao));
    } finally {
      setOcupado(false);
    }
  }

  const iniciar = () =>
    executar(async () => {
      const novo = await obterExercicio(tipo);
      setEx(novo);
      setEscolha(null);
      setMontagem([]);
      setResultado(null);
      setTela("exercicio");
    });

  const abrirProgresso = () =>
    executar(async () => {
      setProgresso(await obterProgresso());
      setTela("progresso");
    });

  const ordenar = ex?.tipo === "ordenar_linhas";
  const resposta: unknown[] | null = !ex
    ? null
    : ordenar
      ? montagem.length === ex.opcoes.length ? montagem : null
      : escolha === null ? null : [escolha];

  const confirmar = () =>
    executar(async () => {
      if (!ex || !resposta) return;
      setResultado(await responder(ex.id, resposta));
    });

  const explicar = () =>
    executar(async () => {
      if (!ex || !resposta || !resultado) return;
      const r = await explicarErro(ex.id, resposta);
      setResultado({ ...resultado, explicacao: r.explicacao });
    });

  const mexer = (pos: number, delta: number) =>
    setMontagem((m) => m.map((p, i) => (i === pos ? [p[0], Math.min(3, Math.max(0, p[1] + delta))] : p)));

  return (
    <main>
      <header className="topo">
        <Cobra />
        <h1>Python no Bolso</h1>
      </header>
      {tela !== "progresso" && (
        <button data-testid="progresso-link" disabled={ocupado} onClick={abrirProgresso}>Meu progresso</button>
      )}

      {erro && (
        <div className="card alerta" role="alert" data-testid={erro.code === "SEM_CONEXAO" ? "erro-conexao" : "erro"}>
          <span className="err">{erro.message}</span>
          {repetir && (
            <button className="prim" data-testid="tentar-de-novo" onClick={() => repetir()}>
              Tentar de novo
            </button>
          )}
        </div>
      )}

      {tela === "inicio" && modo === "menu" && (
        <>
          <p>Escolha como quer treinar.</p>
          <button className="prim grande" data-testid="modo-praticar" onClick={() => setModo("praticar")}>
            Praticar
          </button>
          <button className="prim grande" data-testid="modo-montar" onClick={() => setModo("montar")}>
            Montar código
          </button>
        </>
      )}

      {tela === "inicio" && modo === "montar" && (
        <MontarCodigo executar={executar} ocupado={ocupado} onVoltar={() => setModo("menu")} />
      )}

      {tela === "inicio" && modo === "praticar" && (
        <>
          <p>Um exercício de lógica por vez, só com toques.</p>
          <div className="chips">
            <button aria-pressed={tipo === undefined} onClick={() => setTipo(undefined)}>Todos</button>
            {Object.entries(TIPOS).map(([k, nome]) => (
              <button key={k} aria-pressed={tipo === k} data-testid={`tipo-${k}`} onClick={() => setTipo(k)}>
                {nome}
              </button>
            ))}
          </div>
          <button className="prim" data-testid="iniciar" disabled={ocupado} onClick={iniciar}>
            Começar
          </button>
          {MODO_BLOCOS_LIGADO && (
            <button data-testid="voltar-menu" onClick={() => setModo("menu")}>Trocar de modo</button>
          )}
        </>
      )}

      {tela === "exercicio" && ex && (
        <>
          <p>{TIPOS[ex.tipo]} · {ex.nivel} · {ex.tema}</p>
          <div className="card">
            <strong data-testid="enunciado">{ex.enunciado}</strong>
            {ex.codigo && <pre><code>{ex.codigo}</code></pre>}
          </div>

          {!ordenar &&
            ex.opcoes.map((o, i) => (
              <button key={i} className="linha" data-testid={`opcao-${i}`} aria-pressed={escolha === i}
                disabled={!!resultado} onClick={() => setEscolha(i)}>
                {o}
              </button>
            ))}

          {ordenar && (
            <>
              <p>Toque nas linhas na ordem certa e ajuste o recuo.</p>
              {montagem.map(([idx, nivel], pos) => (
                <div className="row card" key={pos} data-testid={`montada-${pos}`}>
                  <span className="linha" style={{ paddingLeft: nivel * 16 }}>{ex.opcoes[idx]}</span>
                  <button aria-label="menos recuo" disabled={!!resultado} onClick={() => mexer(pos, -1)}>←</button>
                  <button aria-label="mais recuo" disabled={!!resultado} onClick={() => mexer(pos, 1)}>→</button>
                  <button aria-label="remover" disabled={!!resultado}
                    onClick={() => setMontagem((m) => m.filter((_, i) => i !== pos))}>✕</button>
                </div>
              ))}
              {ex.opcoes.map((o, i) =>
                montagem.some((p) => p[0] === i) ? null : (
                  <button key={i} className="linha" data-testid={`linha-${i}`} disabled={!!resultado}
                    onClick={() => setMontagem((m) => [...m, [i, 0]])}>
                    {o}
                  </button>
                ),
              )}
            </>
          )}

          {!resultado && (
            <button className="prim" data-testid="confirmar" disabled={!resposta || ocupado} onClick={confirmar}>
              Confirmar
            </button>
          )}

          {resultado && (
            <div className={`faixa ${resultado.correta ? "certo" : "errado"}`}>
              <span className={resultado.correta ? "ok" : "err"} data-testid="resultado">
                {resultado.correta ? "Resposta correta!" : "Resposta incorreta."}
              </span>
              <span data-testid="explicacao">{resultado.explicacao}</span>
              {!resultado.correta && (
                <button data-testid="explicar-meu-erro" disabled={ocupado} onClick={explicar}>
                  Explicar meu erro
                </button>
              )}
              <button className="prim" data-testid="proximo" disabled={ocupado} onClick={iniciar}>Próximo</button>
            </div>
          )}
          <button data-testid="voltar" onClick={() => setTela("inicio")}>Voltar</button>
        </>
      )}

      {tela === "progresso" && progresso && (
        <>
          <div className="tiles">
            <div className="tile alvo">
              <strong data-testid="total-acertos">{progresso.total_acertos}</strong>
              <span>Acertos</span>
            </div>
            <div className="tile fogo">
              <strong data-testid="sequencia-dias">{progresso.sequencia_dias}</strong>
              <span>Dias seguidos</span>
            </div>
          </div>
          <div className="card">
            {Object.entries(TIPOS).map(([k, nome]) => {
              const pct = Math.round((progresso.taxa_por_tipo[k] ?? 0) * 100);
              return (
                <div className="taxa" key={k}>
                  <span>{nome}: <strong data-testid={`taxa-${k}`}>{pct}%</strong></span>
                  <div className="barra"><i style={{ width: `${pct}%` }} /></div>
                </div>
              );
            })}
          </div>
          <button data-testid="voltar" onClick={() => setTela("inicio")}>Voltar</button>
        </>
      )}
    </main>
  );
}
