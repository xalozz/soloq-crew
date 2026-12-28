import { useRef, useState } from 'react';
import './trailer.css';

const V = '/video/cuesta-de-enero';

/** El tráiler del reto de enero, lo primero de la página. No descarga nada hasta que se pulsa. */
export function Trailer() {
  const video = useRef<HTMLVideoElement>(null);
  const [visto, setVisto] = useState(false); // hasta la primera vez, solo la portada y el botón (los controles taparían el título)
  return (
    <section id="trailer" className="trailer" aria-label="Tráiler: La cuesta de enero">
      <video ref={video} controls={visto} playsInline preload="none" poster={`${V}.jpg`} onPlay={() => setVisto(true)}>
        <source src={`${V}-1080.mp4`} type="video/mp4" />
      </video>
      {visto ? null : (
        <button className="trailer-play" aria-label="Ver el tráiler (2 min 12 s)" onClick={() => { setVisto(true); void video.current?.play().catch(() => {}); }}>
          <span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z" /></svg>Ver el tráiler</span>
        </button>
      )}
    </section>
  );
}
