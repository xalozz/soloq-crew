// Reto de bingo: un cartón de 5×5 por jugador, con las casillas que ya ha tachado (soloq/bingo.py)
import { useApp } from '../ctx';
import { Avatar, Corona } from '../components/ui';
import type { Player } from '../lib/model';
import type { BingoCell, Challenge, Standing } from '../types';
import './bingo.css';

const NIVEL: Record<string, string> = { f: 'Fácil', m: 'Media', d: 'Difícil', v: 'De la vergüenza', libre: 'Libre' };
const MEDALLA = ['🥇', '🥈', '🥉'];
const fecha = (t: number) => new Date(t).toLocaleString('es-ES', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit', timeZone: 'Europe/Madrid' });

/** Ventana de una casilla sin partida que enseñar: qué pide y cómo va */
function Casilla({ c }: { c: BingoCell }) {
  return (
    <div className="bg-det">
      <p><span className="bg-det-ico" aria-hidden="true">{c.ico}</span>{c.desc}.</p>
      {c.t != null ? <p className="pos">{`Tachada el ${fecha(c.t)}`}</p> : null}
      {c.p?.det.length ? <dl>{c.p.det.map(([k, v]) => <div key={k}><dt>{k}</dt><dd>{v}</dd></div>)}</dl> : null}
    </div>
  );
}

function Carton({ s, pos, byName, soon }: { s: Standing; pos: number; byName: Map<string, Player>; soon: boolean }) {
  const { openMatchModal, openModal } = useApp();
  const p = byName.get(s.name);
  const cells = (s.cells ?? []) as BingoCell[];
  const bingo = !!s.bingoAt;
  return (
    <article className={`bg-card ${bingo ? 'bingo' : s.lines ? 'linea' : ''}`}>
      <header className="bg-head">
        <span className="bg-pos">{bingo && pos < 3 ? MEDALLA[pos] : soon ? '' : pos + 1}</span>
        {p ? <Avatar p={p} size={30} /> : null}
        <b className="bg-name">{s.name}<Corona name={s.name} /></b>
        {soon ? null : <span className="bg-count">{s.label}</span>}
      </header>
      <div className="bg-grid">{cells.map((c, i) => {
        const on = c.t != null && c.k != null;
        const tip = `${c.desc} · ${NIVEL[c.lvl]}${on ? ` · tachada el ${fecha(c.t!)}${c.g ? ` (${c.g.champ} ${c.g.k}/${c.g.d}/${c.g.a})` : ''}` : ''}${c.p ? c.p.det.map(([k, v]) => ` · ${k}: ${v}`).join('') : ''}`;
        const kids = <><span className="bg-ico" aria-hidden="true">{c.ico}</span><span className="bg-txt">{c.txt}</span>{on ? <span className="bg-stamp" aria-hidden="true" /> : c.p?.n ? <span className="bg-prog">{c.p.n}</span> : null}</>;
        const cls = `bg-cell lvl-${c.lvl} ${on ? 'on' : ''} ${c.txt.length > 34 ? 'largo' : ''}`;
        return on && c.g?.id
          ? <button key={i} className={`${cls} click`} title={`${tip} · pulsa para ver la partida`} onClick={() => { openMatchModal(c.g!.id!, `${c.txt} · ${s.name}`, p?.main?.riotId); }}>{kids}</button>
          : c.k == null
            ? <div key={i} className={cls} title={tip}>{kids}</div>
            : <button key={i} className={`${cls} click`} title={tip} onClick={() => { openModal(`${c.txt} · ${s.name}`, <Casilla c={c} />); }}>{kids}</button>;
      })}</div>
    </article>
  );
}

export function BingoBoard({ c, byName, finished, soon }: { c: Challenge; byName: Map<string, Player>; finished: boolean; soon: boolean }) {
  const cantados = c.standings.filter((s) => s.bingoAt);
  return (
    <div className="bg">
      <p className="bg-rules">
        {'Cada uno tiene su cartón y las casillas se tachan solas con las partidas de SoloQ. '}
        <b>Línea</b>{' = fila, columna o diagonal. '}<b>Bingo</b>{' = cartón completo: gana el primero en cantarlo y se sigue hasta el final por el 2.º y el 3.º.'}
        {soon ? ' Ya podéis ir mirando vuestro cartón.' : ''}
      </p>
      {!soon ? (
        <p className="bg-news">
          {c.firstLine ? <span>{`📢 Primera línea: `}<b>{c.firstLine}</b></span> : <span className="muted">Nadie ha cantado línea todavía</span>}
          {cantados.length ? <span>{'🎉 Bingo: '}<b>{cantados.map((s) => s.name).join(' · ')}</b></span> : null}
          {finished ? null : <span className="muted">Pulsa una casilla tachada para ver la partida, o una pendiente para ver cómo va</span>}
        </p>
      ) : null}
      <div className="bg-cards">{c.standings.map((s, i) => <Carton key={s.name} s={s} pos={i} byName={byName} soon={soon} />)}</div>
      <p className="bg-legend">
        <span className="lvl-f">Fácil</span><span className="lvl-m">Media</span><span className="lvl-d">Difícil</span><span className="lvl-v">De la vergüenza</span>
      </p>
    </div>
  );
}
