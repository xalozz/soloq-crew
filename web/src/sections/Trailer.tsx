import { useRef, useState } from 'react';
import './trailer.css';

interface Video { id: string; nombre: string; dura: string; cine?: boolean }

// El primero es el que sale al entrar. `cine`: lleva franjas negras arriba y abajo, que en la página se recortan.
const VIDEOS: Video[] = [
  { id: 'bingo-navideno', nombre: 'El bingo navideño', dura: '4 min 52 s' },
  { id: 'cuesta-de-enero', nombre: 'La cuesta de enero', dura: '2 min 12 s', cine: true },
];

/** Los vídeos del grupo, lo primero de la página. No descargan nada hasta que se pulsan. */
export function Trailer() {
  const [v, setV] = useState(VIDEOS[0]!);
  return (
    <section id="trailer" className="trailer" aria-label="Vídeos">
      <Reproductor key={v.id} v={v} />
      <div className="trailer-lista" role="group" aria-label="Elegir vídeo">
        {VIDEOS.map((x) => (
          <button key={x.id} aria-pressed={x.id === v.id} onClick={() => setV(x)}>{x.nombre}</button>
        ))}
      </div>
    </section>
  );
}

function Reproductor({ v }: { v: Video }) {
  const video = useRef<HTMLVideoElement>(null);
  const [visto, setVisto] = useState(false); // hasta la primera vez, solo la portada y el botón (los controles taparían el título)
  return (
    <div className="trailer-marco">
      <video ref={video} className={v.cine ? 'cine' : undefined} aria-label={v.nombre} controls={visto} playsInline preload="none"
        poster={`/video/${v.id}.jpg`} onPlay={() => setVisto(true)}>
        <source src={`/video/${v.id}-1080.mp4`} type="video/mp4" />
      </video>
      {visto ? null : (
        <button className="trailer-play" aria-label={`Ver «${v.nombre}» (${v.dura})`} onClick={() => { setVisto(true); void video.current?.play().catch(() => {}); }}>
          <span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z" /></svg>Ver el vídeo</span>
        </button>
      )}
    </div>
  );
}
