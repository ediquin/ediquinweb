#!/usr/bin/env python3
"""Migración única (02/12/2026): el español pasa de la raíz a es/ para que la raíz sea inglés.

    index.html          → es/index.html
    diseno/index.html   → es/diseno/index.html
    software/index.html → es/software/index.html

Ajusta las rutas relativas (un nivel más), los enlaces entre páginas traducidas, el selector de idioma,
canonical, og:url y hreflang (x-default = inglés). Después: python3 herramientas/construir_en.py
(escribe el inglés en la raíz y las páginas de redirección de en/). Ya aplicada: no hace nada.
"""
import posixpath
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BASE = 'https://ediquin.github.io/ediquinweb/'
PAGINAS = ['', 'diseno/', 'software/']
ATRIB = r'(src|href|poster|data-src|data-grande|data-vista|data-montana3d)="([^"]+)"'


def relativa(destino, carpeta):
    r = posixpath.relpath(destino, carpeta.rstrip('/') or '/')
    if destino.endswith('/'):
        r = './' if r == '.' else r + '/'
    return r


def mover(s, c):
    viejo, nuevo = '/' + c, '/es/' + c

    def local(u):
        if re.match(r'(https?:|mailto:|#|/|data:)', u):
            return u
        base, sep, frag = u.partition('#')
        destino = posixpath.normpath(posixpath.join(viejo, base or '.'))
        if base.endswith('/') or base in ('', '.') or destino == '/':
            destino = destino.rstrip('/') + '/'
        pag = destino.lstrip('/')
        if pag.startswith('en/') and pag[3:] in PAGINAS:     # selector de idioma: el inglés queda en la raíz
            destino = '/' + pag[3:]
        elif pag in PAGINAS:                                  # otra página en español: ahora en es/
            destino = '/es/' + pag
        return relativa(destino, nuevo) + sep + frag

    s = re.sub(ATRIB, lambda m: f'{m[1]}="{local(m[2])}"', s)
    s = re.sub(r'srcset="([^"]+)"', lambda m: 'srcset="' + ', '.join(
        ' '.join([local(p.split()[0])] + p.split()[1:]) for p in m[1].split(',')) + '"', s)
    s = s.replace(f'<link rel="canonical" href="{BASE}{c}">', f'<link rel="canonical" href="{BASE}es/{c}">')
    s = s.replace(f'<meta property="og:url" content="{BASE}{c}">', f'<meta property="og:url" content="{BASE}es/{c}">')
    s = s.replace(f'<link rel="alternate" hreflang="es" href="{BASE}{c}">', f'<link rel="alternate" hreflang="es" href="{BASE}es/{c}">')
    s = s.replace(f'<link rel="alternate" hreflang="en" href="{BASE}en/{c}">', f'<link rel="alternate" hreflang="en" href="{BASE}{c}">')
    s = s.replace(f'<link rel="alternate" hreflang="x-default" href="{BASE}{c}">', f'<link rel="alternate" hreflang="x-default" href="{BASE}{c}">')
    return s


if __name__ == '__main__':
    if (RAIZ / 'es' / 'index.html').exists():
        raise SystemExit('Ya migrado: es/index.html existe.')
    for c in PAGINAS:
        origen = RAIZ / c / 'index.html'
        s = mover(origen.read_text(encoding='utf-8'), c)
        assert '<html lang="es">' in s, c
        destino = RAIZ / 'es' / c / 'index.html'
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(s, encoding='utf-8')
        origen.unlink()
        print(f'{c}index.html → es/{c}index.html')
