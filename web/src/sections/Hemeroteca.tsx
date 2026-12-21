// Hemeroteca: la portada de «The SoloQ Times» del último reto terminado y el palmarés de todos.
// Los datos (palmarés congelado + crónica) los añade el servidor a data.json: soloq/palmares.py y soloq/cronica.py.
import { useApp } from '../ctx';
import { Avatar, Corona } from '../components/ui';
import { Trofeo, daTrofeo } from '../components/Trofeo';
import type { Player } from '../lib/model';
import type { Palmares } from '../types';
import { rangeLabel } from '../lib/util';
import './hemeroteca.css';

function Foto({ name, byName, size, pie }: { name: string; byName: Map<string, Player>; size: number; pie: string }) {
  const p = byName.get(name);
  return (
    <figure className="np-photo">
      <div className="np-halftone">{p ? <Avatar p={p} size={size} /> : <span className="np-nophoto">{name.slice(0, 1)}</span>}</div>
      <figcaption>{pie}</figcaption>
    </figure>
  );
}

function Clasificacion({ p }: { p: Palmares }) {
  return (
    <table className="np-table">
      <caption>Clasificación final</caption>
      <tbody>{p.standings.map((s, i) => {
        const win = p.winners?.includes(s.name);
        return (
          <tr key={s.name} className={win ? 'win' : ''}>
            <td className="np-pos">{win ? '🏆' : `${i + 1}.`}</td>
            <td><b>{s.name}</b>{s.ficha ? <small>{` ${s.ficha.games} p. · ${s.ficha.wins}-${s.ficha.losses}`}</small> : null}</td>
            <td className="np-res">{s.label}</td>
          </tr>
        );
      })}</tbody>
    </table>
  );
}

export function Periodico({ p }: { p: Palmares }) {
  const { model } = useApp();
  const byName = new Map(model.map((x) => [x.name, x]));
  const c = p.cronica;
  return (
    <article className="np">
      <header className="np-mast">
        <div className="np-ears">
          <span className="np-ear">{c.lema}</span>
          <span className="np-ear right">{`Nº ${c.numero} · Precio: ${c.precio}`}</span>
        </div>
        <h3 className="np-name">{c.periodico}</h3>
        <div className="np-dateline"><span>{c.fecha}</span><span>Edición especial · Retos</span><span>soloq.xalozz.es</span></div>
      </header>

      <p className="np-kicker">{c.antetitulo}</p>
      <h2 className="np-head">{c.titular}</h2>
      {c.subtitulo ? <p className="np-deck">{c.subtitulo}</p> : null}

      <div className="np-body">
        {c.foto ? <Foto name={c.foto.name} byName={byName} size={160} pie={c.foto.pie} /> : null}
        <p className="np-byline">{c.firma}</p>
        <p className="np-lede">{c.entradilla}</p>
        {c.cuerpo.map((t, i) => <p key={i}>{t}</p>)}
        {p.stake ? <p className="np-stake">{`En juego estaba: ${p.stake}. Que se cumpla.`}</p> : null}
      </div>

      {daTrofeo(p) ? (
        <figure className="np-cup">
          <div className="np-halftone"><Trofeo p={p} /></div>
          <figcaption>
            <h4>La copa ya tiene dueño</h4>
            <p>{`Dos astas de reno por asas, tres bolas que nadie sabe de dónde han salido y el nombre de ${p.winners!.join(' y ')} grabado en la peana, para que no haya discusiones. El reno no ha querido hacer declaraciones.`}</p>
            <small>Arrástrala para darle la vuelta.</small>
          </figcaption>
        </figure>
      ) : null}

      <div className="np-row">
        {c.despiece ? (
          <aside className="np-box np-shame">
            <h4>{c.despiece.titulo}</h4>
            <Foto name={c.despiece.name} byName={byName} size={96} pie={c.despiece.pie} />
            <p>{c.despiece.texto}</p>
          </aside>
        ) : null}
        <aside className="np-box">
          <Clasificacion p={p} />
          {c.cifras.length ? (
            <>
              <h4>Las cifras</h4>
              <ul className="np-figs">{c.cifras.map((x, i) => <li key={i}><b>{x.n}</b>{` ${x.t}`}</li>)}</ul>
            </>
          ) : null}
        </aside>
        <aside className="np-box">
          <h4>Las notas del redactor</h4>
          <ul className="np-notes">{c.notas.map((x) => (
            <li key={x.name}><span className="np-grade">{x.nota}</span><span><b>{x.name}</b>{` ${x.texto}`}</span></li>
          ))}</ul>
        </aside>
      </div>

      {c.breves.length || c.anuncios.length ? (
        <div className="np-row np-row-low">
          {c.breves.length ? (
            <section className="np-box np-briefs">
              <h4>Breves</h4>
              {c.breves.map((b, i) => <p key={i}><b>{`${b.titulo}. `}</b>{b.texto}</p>)}
            </section>
          ) : null}
          {c.anuncios.length ? (
            <section className="np-box np-ads">
              <h4>Anuncios por palabras</h4>
              {c.anuncios.map((a, i) => <p key={i}>{a}</p>)}
            </section>
          ) : null}
        </div>
      ) : null}
      {c.tiempo ? <footer className="np-weather">{c.tiempo}</footer> : null}
    </article>
  );
}

export function Hemeroteca() {
  const { data, model, openModal } = useApp();
  const list = data.palmares ?? [];
  if (!list.length) return <p className="empty">Cuando termine el primer reto, aquí saldrá su crónica.</p>;
  const byName = new Map(model.map((p) => [p.name, p]));
  const [ultimo] = list;
  const vitrina = Object.entries(data.titulos ?? {}).sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]));
  return (
    <>
      <Periodico p={ultimo} />
      <div className="panel palm">
        <h3 className="card-title">Palmarés</h3>
        <p className="card-sub">Todos los retos terminados, con su ganador · el último campeón lleva 🏆 junto a su nombre en toda la web</p>
        <div className="palm-list">{list.map((p) => {
          const jugaron = p.standings.filter((s) => s.ficha?.games); // quien no juega no es farolillo rojo
          const last = jugaron.length > 1 ? jugaron[jugaron.length - 1] : null;
          const winners = p.winners ?? [];
          const w = winners.length ? p.standings.find((s) => s.name === winners[0]) : null;
          return (
            <div key={p.id} className="palm-row">
              <div className="palm-ret"><b>{p.title}</b><small className="muted">{rangeLabel(p.from, p.to)}</small></div>
              <div className="palm-win">
                {winners.length ? winners.map((n) => {
                  const pl = byName.get(n);
                  return <span key={n} className="palm-who">{pl ? <Avatar p={pl} size={26} /> : null}<b>{`🏆 ${n}`}</b><Corona name={n} /></span>;
                }) : <span className="muted">Desierto</span>}
                {w ? <small className="pos">{w.label}</small> : null}
                {(p.podio ?? []).length > 1 ? <small className="muted">{p.podio!.slice(1).map((n, i) => `${i ? '🥉' : '🥈'} ${n}`).join(' · ')}</small> : null}
              </div>
              <div className="palm-last">{last && !winners.includes(last.name) ? <><small className="muted">Farolillo rojo</small><span>{`${last.name} · `}<span className="neg">{last.label}</span></span></> : null}</div>
              <button className="palm-read" onClick={() => openModal(p.title, <Periodico p={p} />, { wide: true })}>Leer la crónica</button>
            </div>
          );
        })}</div>
        {list.some(daTrofeo) ? (
          <div className="palm-cups">{list.filter(daTrofeo).map((p) => (
            <figure key={p.id} className="palm-cup">
              <Trofeo p={p} />
              <figcaption><b>{p.winners!.join(' · ')}</b><small className="muted">{p.title}</small></figcaption>
            </figure>
          ))}</div>
        ) : null}
        {vitrina.length ? (
          <div className="palm-shelf">
            <small className="muted">Vitrina</small>
            {vitrina.map(([n, k]) => <span key={n} className="palm-trophies" title={`${k} reto${k > 1 ? 's' : ''} ganado${k > 1 ? 's' : ''}`}>{`${n} ${'🏆'.repeat(Math.min(k, 6))}${k > 6 ? ` ×${k}` : ''}`}</span>)}
          </div>
        ) : null}
      </div>
    </>
  );
}
