"use client";

import { useEffect, useState } from "react";
import {
  obterMontagem,
  obterTrilhas,
  responderMontagem,
  type Exercicio,
  type ResultadoMontagem,
  type TrilhaDisponivel,
} from "../lib/api";
import {
  NIVEIS_MONTAR,
  TRILHAS,
  adicionarBloco,
  blocosUsados,
  desfazer,
  indentar,
  limpar,
  montagemVazia,
  novaLinha,
  paraResposta,
} from "../lib/montagem";

type Props = {
  executar: (acao: () => Promise<void>) => Promise<void>; // erro vira mensagem e "tentar de novo" na página
  ocupado: boolean;
  onVoltar: () => void;
};

/** Tela do modo "Montar código": trilhas (REQ-050), toque nos blocos e correção por linha (REQ-049, REQ-051). */
export default function MontarCodigo({ executar, ocupado, onVoltar }: Props) {
  const [tema, setTema] = useState<string | null>(null);
  const [nivel, setNivel] = useState<string>("iniciante");
  const [ex, setEx] = useState<Exercicio | null>(null);
  const [m, setM] = useState(montagemVazia);
  const [resultado, setResultado] = useState<ResultadoMontagem | null>(null);

  // REQ-052: undefined = carregando; null = a consulta falhou (mostra todas as trilhas, como antes).
  const [disponiveis, setDisponiveis] = useState<TrilhaDisponivel[] | null | undefined>(undefined);
  useEffect(() => {
    obterTrilhas().then(setDisponiveis, () => setDisponiveis(null));
  }, []);

  const abrir = (t: string) =>
    executar(async () => {
      const novo = await obterMontagem(t, nivel);
      setTema(t);
      setEx(novo);
      setM(montagemVazia());
      setResultado(null);
    });

  const resposta = paraResposta(m);
  const usados = blocosUsados(m);
  const travado = !!resultado || ocupado;

  const confirmar = () =>
    executar(async () => {
      if (!ex || !resposta) return;
      setResultado(await responderMontagem(ex.id, resposta));
    });

  if (!ex || tema === null) {
    const total = (t: string) => disponiveis?.find((d) => d.tema === t && d.nivel === nivel)?.total;
    const visiveis = disponiveis === null ? TRILHAS : TRILHAS.filter((t) => (total(t.tema) ?? 0) > 0);
    return (
      <>
        <p>Escolha uma trilha e o tamanho do que vai montar.</p>
        <div className="chips">
          {NIVEIS_MONTAR.map((n) => (
            <button key={n.nivel} aria-pressed={nivel === n.nivel} data-testid={`nivel-${n.nivel}`}
              onClick={() => setNivel(n.nivel)}>
              {n.nome}
            </button>
          ))}
        </div>
        <p data-testid="nivel-tamanho">{NIVEIS_MONTAR.find((n) => n.nivel === nivel)?.tamanho}</p>
        {disponiveis === undefined && <p data-testid="trilhas-carregando">Carregando trilhas…</p>}
        {disponiveis !== undefined && visiveis.length === 0 && (
          <p data-testid="trilhas-vazio">Esse nível ainda não tem exercícios. Tente outro nível.</p>
        )}
        {disponiveis !== undefined && visiveis.map((t) => (
          <button key={t.tema} className="prim grande" data-testid={`trilha-${t.tema}`} disabled={ocupado}
            onClick={() => abrir(t.tema)}>
            {t.nome}
            {total(t.tema) !== undefined && (
              <small> · {total(t.tema)} {total(t.tema) === 1 ? "exercício" : "exercícios"}</small>
            )}
          </button>
        ))}
        <button data-testid="voltar-menu" onClick={onVoltar}>Voltar</button>
      </>
    );
  }

  const linhasComBloco = m.linhas.filter((l) => l.blocos.length > 0);
  return (
    <>
      <p>Montar código · {ex.nivel} · {ex.tema}</p>
      <div className="card">
        <strong data-testid="enunciado">{ex.enunciado}</strong>
      </div>

      <div className="card" data-testid="montagem">
        {linhasComBloco.length === 0 && <span className="linha">Toque nos blocos para montar o código.</span>}
        {linhasComBloco.map((l, k) => (
          <span key={k} data-testid={`montada-${k}`} className={`linha ${
            resultado ? (resultado.linhas[k] ? "ok" : "err") : ""}`}
            style={{ paddingLeft: l.nivel * 16 }}>
            {l.blocos.map((b) => ex.opcoes[b]).join(" ")}
          </span>
        ))}
      </div>

      <div className="chips">
        {ex.opcoes.map((o, i) =>
          usados.includes(i) ? null : (
            <button key={i} className="linha" data-testid={`bloco-${i}`} disabled={travado}
              onClick={() => setM((x) => adicionarBloco(x, i))}>
              {o}
            </button>
          ),
        )}
      </div>

      <div className="chips">
        <button data-testid="nova-linha" disabled={travado} onClick={() => setM((x) => novaLinha(x))}>Nova linha</button>
        <button data-testid="menos-recuo" aria-label="menos recuo" disabled={travado}
          onClick={() => setM((x) => indentar(x, -1))}>←</button>
        <button data-testid="mais-recuo" aria-label="mais recuo" disabled={travado}
          onClick={() => setM((x) => indentar(x, 1))}>→</button>
        <button data-testid="desfazer" disabled={travado} onClick={() => setM((x) => desfazer(x))}>Desfazer</button>
        <button data-testid="limpar" disabled={travado} onClick={() => setM((x) => limpar(x))}>Limpar</button>
      </div>

      {!resultado && (
        <button className="prim" data-testid="confirmar" disabled={!resposta || ocupado} onClick={confirmar}>
          Confirmar
        </button>
      )}

      {resultado && (
        <div className={`faixa ${resultado.correta ? "certo" : "errado"}`}>
          <span className={resultado.correta ? "ok" : "err"} data-testid="resultado">
            {resultado.correta ? "Montagem correta!" : "Montagem incorreta."}
          </span>
          {resultado.dica && <span data-testid="dica">{resultado.dica}</span>}
          <span data-testid="explicacao">{resultado.explicacao}</span>
          <button className="prim" data-testid="proximo" disabled={ocupado} onClick={() => abrir(tema)}>Próximo</button>
        </div>
      )}
      <button data-testid="voltar-trilhas" onClick={() => { setEx(null); setTema(null); }}>Voltar às trilhas</button>
    </>
  );
}
