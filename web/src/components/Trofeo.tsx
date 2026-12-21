// Trofeo 3D del Bingo: se descarga al acercarse a la pantalla. Sin 3D (WebGL) se queda la foto fija.
import { useEffect, useRef, useState } from 'react';
import type { Palmares } from '../types';
import './trofeo.css';

const foto = new URL('../assets/trofeo-bingo.webp', import.meta.url).href;

/** ¿Este reto da trofeo? De momento, solo los bingos con ganador. */
export const daTrofeo = (p: Palmares) => p.type === 'bingo' && !!p.winners?.length;

export function Trofeo({ p }: { p: Palmares }) {
  const caja = useRef<HTMLDivElement>(null);
  const [listo, setListo] = useState(false);
  const nombre = (p.winners ?? []).join(' · ');
  const at = p.standings.find((s) => s.name === p.winners?.[0])?.bingoAt as number | null | undefined;
  const detalle = at ? `Cartón completo · ${new Date(at).toLocaleDateString('es-ES', { day: 'numeric', month: 'long', timeZone: 'Europe/Madrid' })}` : undefined;
  useEffect(() => {
    const el = caja.current;
    if (!el) return;
    let vivo = true, quitar: (() => void) | undefined;
    const io = new IntersectionObserver(([e]) => {
      if (!e.isIntersecting) return;
      io.disconnect();
      import('../lib/trofeo3d')
        .then((m) => m.montar(el, { nombre, detalle }, () => vivo))
        .then((q) => { if (vivo) { quitar = q; setListo(true); } else q(); })
        .catch(() => {});
    }, { rootMargin: '300px' });
    io.observe(el);
    return () => { vivo = false; io.disconnect(); quitar?.(); setListo(false); };
  }, [nombre, detalle]);
  return (
    <div ref={caja} className={`trofeo${listo ? ' listo' : ''}`} role="img" aria-label={`Trofeo de ${p.title}, para ${nombre}`}>
      <img src={foto} alt="" loading="lazy" />
    </div>
  );
}
