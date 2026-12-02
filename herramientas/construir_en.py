#!/usr/bin/env python3
"""Genera la versión en inglés (la raíz del sitio) a partir de las páginas en español de es/.

Desde el 02/12/2026 el inglés es el idioma por defecto: es/index.html, es/diseno/ y es/software/ son la fuente
en español, y este script escribe index.html, diseno/ y software/ en inglés, más las páginas de redirección
de las direcciones viejas en/, en/diseno/ y en/software/ (GitHub Pages no permite 301).

Uso: python3 herramientas/construir_en.py
Cada par (español, inglés) debe aparecer en las páginas; si un texto cambió, el script se detiene
y dice cuál, para actualizar la traducción. Al final avisa si quedó texto que parece español.
"""
import posixpath
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BASE = 'https://ediquin.github.io/ediquinweb/'
# Páginas con versión en inglés (ruta de la carpeta, '' = inicio). Sus enlaces entre sí se quedan en inglés.
PAGINAS = ['', 'diseno/', 'software/']


def relativa(destino, carpeta):
    """URL relativa desde la carpeta pública `carpeta` ('/' o '/diseno/') hasta `destino`."""
    r = posixpath.relpath(destino, carpeta.rstrip('/') or '/')
    if destino.endswith('/'):
        r = './' if r == '.' else r + '/'
    return r


def rutas(s, carpeta):
    """La fuente vive en es/<carpeta> y la página inglesa en <carpeta>: se recalculan las rutas locales.
    Los enlaces a otra página traducida apuntan a su versión inglesa; el selector de idioma se cambia aparte."""
    origen, destino_dir = '/es/' + carpeta, '/' + carpeta

    def local(u):
        if re.match(r'(https?:|mailto:|#|/|data:)', u):
            return u
        base, sep, frag = u.partition('#')
        destino = posixpath.normpath(posixpath.join(origen, base or '.'))
        if base.endswith('/') or base in ('', '.') or destino == '/':
            destino = destino.rstrip('/') + '/'
        pag = destino.lstrip('/')
        if pag.startswith('es/') and pag[3:] in PAGINAS:
            destino = '/' + pag[3:]
        return relativa(destino, destino_dir) + sep + frag
    s = re.sub(r'(src|href|poster|data-src|data-grande|data-vista|data-montana3d)="([^"]+)"', lambda m: f'{m[1]}="{local(m[2])}"', s)
    return re.sub(r'srcset="([^"]+)"', lambda m: 'srcset="' + ', '.join(
        ' '.join([local(x.strip().split()[0])] + x.strip().split()[1:]) for x in m[1].split(',')) + '"', s)

paginas = {c: rutas((RAIZ / 'es' / c / 'index.html').read_text(encoding='utf-8'), c) for c in PAGINAS}

# 2. Textos. Orden: primero los fragmentos largos que contienen a otros más cortos.
PARES = [
    ('<html lang="es">', '<html lang="en">'),
    ('>Verlo en LinkedIn <svg', '>See it on LinkedIn <svg'),
    ('<p class="cert-mas">Los certificados están publicados en mi perfil: ', '<p class="cert-mas">The certificates are published on my profile: '),
    ('>Ver los certificados en LinkedIn <svg', '>See the certificates on LinkedIn <svg'),
    ('aria-label="Pausar los videos"', 'aria-label="Pause the videos"'),
    # ---- 26/11/2026 (2): nombres técnicos, palabras clave y certificaciones (del CV del 26/11) ----
    ('<ul class="etiquetas etiquetas-area revelar" aria-label="Habilidades"><li>Identidad visual</li><li>Branding</li><li>Diseño editorial</li><li>Impresión</li><li>Logos 3D</li><li>Diseño de indumentaria</li><li>Canva</li><li>Figma</li><li>Blender</li><li>Three.js</li></ul>',
     '<ul class="etiquetas etiquetas-area revelar" aria-label="Skills"><li>Visual identity</li><li>Branding</li><li>Editorial design</li><li>Print</li><li>3D logos</li><li>Apparel design</li><li>Canva</li><li>Figma</li><li>Blender</li><li>Three.js</li></ul>'),
    ('<ul class="etiquetas etiquetas-area revelar" aria-label="Habilidades"><li>Edición de video</li><li>Motion graphics</li><li>Animación 3D</li><li>Guion</li><li>Locución</li><li>Subtitulado</li><li>Corrección de color</li><li>DaVinci Resolve</li><li>Kdenlive</li><li>Remotion</li><li>Blender</li><li>FFmpeg</li></ul>',
     '<ul class="etiquetas etiquetas-area revelar" aria-label="Skills"><li>Video editing</li><li>Motion graphics</li><li>3D animation</li><li>Scriptwriting</li><li>Voice-over</li><li>Subtitling</li><li>Color correction</li><li>DaVinci Resolve</li><li>Kdenlive</li><li>Remotion</li><li>Blender</li><li>FFmpeg</li></ul>'),
    ('<ul class="etiquetas etiquetas-area revelar" aria-label="Habilidades"><li>Fotomontaje</li><li>Retoque</li><li>Corrección de color</li><li>Composición</li><li>Miniaturas</li><li>Exportación web (WebP)</li></ul>',
     '<ul class="etiquetas etiquetas-area revelar" aria-label="Skills"><li>Photo compositing</li><li>Retouching</li><li>Color correction</li><li>Composition</li><li>Thumbnails</li><li>Web export (WebP)</li></ul>'),
    ('<ul class="etiquetas etiquetas-area revelar" aria-label="Habilidades"><li>IA generativa</li><li>Prompt engineering</li><li>Generación de imagen</li><li>Higgsfield</li><li>ElevenLabs</li><li>Agentes de diseño</li></ul>',
     '<ul class="etiquetas etiquetas-area revelar" aria-label="Skills"><li>Generative AI</li><li>Prompt engineering</li><li>Image generation</li><li>Higgsfield</li><li>ElevenLabs</li><li>Design agents</li></ul>'),
    ('<ul class="etiquetas etiquetas-area revelar" aria-label="Habilidades"><li>Professional Services Engineer</li><li>QA y validación de migraciones</li><li>Atención a clientes en inglés</li><li>Docencia universitaria</li><li>Scrum</li></ul>',
     '<ul class="etiquetas etiquetas-area revelar" aria-label="Skills"><li>Professional Services Engineer</li><li>QA and migration validation</li><li>English-speaking clients</li><li>University teaching</li><li>Scrum</li></ul>'),
    ('<ul class="etiquetas etiquetas-area revelar" aria-label="Habilidades"><li>Front-end</li><li>Back-end</li><li>HTML · CSS · JavaScript</li><li>React</li><li>REST APIs</li><li>Python</li><li>PHP</li><li>Supabase</li><li>PostgreSQL</li><li>Accesibilidad WCAG</li><li>Rendimiento web</li><li>Sitios bilingües</li></ul>',
     '<ul class="etiquetas etiquetas-area revelar" aria-label="Skills"><li>Front-end</li><li>Back-end</li><li>HTML · CSS · JavaScript</li><li>React</li><li>REST APIs</li><li>Python</li><li>PHP</li><li>Supabase</li><li>PostgreSQL</li><li>WCAG accessibility</li><li>Web performance</li><li>Bilingual websites</li></ul>'),
    ('<ul class="etiquetas etiquetas-area revelar" aria-label="Habilidades"><li>Flutter</li><li>Android</li><li>Apps web instalables (PWA)</li><li>Supabase</li><li>Lector QR</li><li>Sin conexión</li><li>Pruebas en Android</li></ul>',
     '<ul class="etiquetas etiquetas-area revelar" aria-label="Skills"><li>Flutter</li><li>Android</li><li>Installable web apps (PWA)</li><li>Supabase</li><li>QR reader</li><li>Offline</li><li>Android testing</li></ul>'),
    ('<ul class="etiquetas etiquetas-area revelar" aria-label="Habilidades"><li>Agentes de IA</li><li>Flujos agénticos</li><li>LangGraph</li><li>CrewAI</li><li>n8n</li><li>Model Context Protocol</li><li>Claude Code</li><li>Codex</li><li>Evaluación de agentes</li></ul>',
     '<ul class="etiquetas etiquetas-area revelar" aria-label="Skills"><li>AI agents</li><li>Agentic workflows</li><li>LangGraph</li><li>CrewAI</li><li>n8n</li><li>Model Context Protocol</li><li>Claude Code</li><li>Codex</li><li>Agent evaluation</li></ul>'),
    ('<ul class="etiquetas etiquetas-area revelar" aria-label="Habilidades"><li>Linux</li><li>Virtualización</li><li>Caddy</li><li>Cloudflare Tunnel</li><li>Pruebas automáticas</li><li>Respaldos</li><li>Parches de seguridad</li><li>Git · GitHub</li><li>GCP · AWS · DigitalOcean</li></ul>',
     '<ul class="etiquetas etiquetas-area revelar" aria-label="Skills"><li>Linux</li><li>Virtualization</li><li>Caddy</li><li>Cloudflare Tunnel</li><li>Automated testing</li><li>Backups</li><li>Security patching</li><li>Git · GitHub</li><li>GCP · AWS · DigitalOcean</li></ul>'),
    ('<p class="heroe-rol">Ingeniero electrónico · Desarrollador full-stack · Automatización con IA · Diseño y video</p>',
     '<p class="heroe-rol">Electronics engineer · Full-stack developer · AI automation · Design and video</p>'),
    ('<li>Diseño gráfico y branding</li>',
     '<li>Graphic design and branding</li>'),
    ('<li>Edición de video y motion graphics</li>',
     '<li>Video editing and motion graphics</li>'),
    ('<li>Animación 3D (Blender, Three.js)</li>',
     '<li>3D animation (Blender, Three.js)</li>'),
    ('<li>IA generativa: imagen, voz y video</li>',
     '<li>Generative AI: image, voice and video</li>'),
    ('<li>Desarrollo full-stack y DevOps</li>',
     '<li>Full-stack development and DevOps</li>'),
    ('<li>Desarrollo móvil (Flutter)</li>',
     '<li>Mobile development (Flutter)</li>'),
    ('<li>IA agéntica: agentes, LangGraph y MCP</li>',
     '<li>Agentic AI: agents, LangGraph and MCP</li>'),
    ('<li>QA y automatización de pruebas</li>',
     '<li>QA and test automation</li>'),
    ('<p class="pagina-lead">Diseño gráfico, branding, edición de video y motion graphics: afiches, escudos y uniformes para la iglesia, identidades y logos 3D para marcas, y Shorts que comparten el Mensaje. Uso la IA generativa como parte del taller y termino cada pieza con criterio de diseño.</p>',
     '<p class="pagina-lead">Graphic design, branding, video editing and motion graphics: posters, badges and uniforms for the church, identities and 3D logos for brands, and Shorts that share the Message. Generative AI is part of my workshop, and I finish every piece with a designer\'s judgement.</p>'),
    ('<a href="#diseno">Diseño gráfico</a>',
     '<a href="#diseno">Graphic design</a>'),
    ('<a href="#video">Video y motion</a>',
     '<a href="#video">Video and motion</a>'),
    ('<a href="#foto">Fotografía</a>',
     '<a href="#foto">Photography</a>'),
    ('<a href="#ia-creativa">IA generativa</a>',
     '<a href="#ia-creativa">Generative AI</a>'),
    ('<a href="#apps">Desarrollo móvil</a>',
     '<a href="#apps">Mobile development</a>'),
    ('<a href="#certificaciones">Certificaciones</a>',
     '<a href="#certificaciones">Certifications</a>'),
    ('<p class="pre">Diseño gráfico y branding</p>',
     '<p class="pre">Graphic design and branding</p>'),
    ('<p class="pre">Edición de video y motion graphics</p>',
     '<p class="pre">Video editing and motion graphics</p>'),
    ('<p class="pre">Retoque y composición fotográfica</p>',
     '<p class="pre">Photo retouching and compositing</p>'),
    ('<p class="pre">IA generativa</p>',
     '<p class="pre">Generative AI</p>'),
    ('<h3>IA generativa</h3><ul><li>Generadores de imagen</li><li>Higgsfield</li><li>ElevenLabs</li><li>Skills propias para Claude Code</li></ul>',
     '<h3>Generative AI</h3><ul><li>Image generators</li><li>Higgsfield</li><li>ElevenLabs</li><li>My own Claude Code skills</li></ul>'),
    ('<p class="pre">Desarrollo full-stack</p>',
     '<p class="pre">Full-stack development</p>'),
    ('<p class="pre">Desarrollo móvil y apps</p>',
     '<p class="pre">Mobile development and apps</p>'),
    ('<p class="pre">DevOps e infraestructura</p>',
     '<p class="pre">DevOps and infrastructure</p>'),
    ('<h3>Web y móvil</h3>',
     '<h3>Web and mobile</h3>'),
    ('<h3>QA y DevOps</h3>',
     '<h3>QA and DevOps</h3>'),
    ('<p class="pre">Certificaciones y formación</p>',
     '<p class="pre">Certifications and training</p>'),
    ('<h2 id="cert-t">Aprender es parte <em>del trabajo.</em></h2>',
     '<h2 id="cert-t">Learning is part <em>of the job.</em></h2>'),
    ('<p class="area-intro">Título de ingeniero, un diplomado y cursos al día en IA agéntica, nube y desarrollo. Los nombres de los cursos van como los emite cada institución.</p>',
     '<p class="area-intro">An engineering degree, a postgraduate diploma and up-to-date courses in agentic AI, cloud and development. Course names appear as each institution issues them.</p>'),
    ('<h3>Ingeniería Electrónica</h3><p>Mención en Sistemas de Computación · 2016–2022</p>',
     '<h3>Electronic Engineering</h3><p>Major in Computer Systems · 2016–2022</p>'),
    ('<h3>Diplomado en Educación Superior Basada en Competencias</h3>',
     '<h3>Diploma in Competency-Based Higher Education</h3>'),
    ('<p class="cert-quien">CodeRoad · Reconocimiento</p>',
     '<p class="cert-quien">CodeRoad · Award</p>'),
    ('<p>Septiembre de 2025, por la opinión de los clientes</p>',
     '<p>September 2025, for positive customer feedback</p>'),
    ('<li>Hackatones de IA agéntica <span>2025 y 2026</span></li>',
     '<li>Agentic AI hackathons <span>2025 and 2026</span></li>'),
    ('<li>Pensamiento computacional con Python <span>2019</span></li>',
     '<li>Computational thinking with Python <span>2019</span></li>'),
    ('<li>Programación orientada a objetos con Python <span>2020</span></li>',
     '<li>Object-oriented programming with Python <span>2020</span></li>'),
    ('<li>Curso de PHP <span>2020</span></li>',
     '<li>PHP course <span>2020</span></li>'),
    ('<li>Inglés práctico <span>2020</span></li>',
     '<li>Practical English <span>2020</span></li>'),
    ('<p class="cert-quien">Idiomas</p>',
     '<p class="cert-quien">Languages</p>'),
    ('<li>Español <span>nativo</span></li><li>Inglés <span>profesional</span></li>',
     '<li>Spanish <span>native</span></li><li>English <span>professional working proficiency</span></li>'),
    # ---- 26/11/2026: tres páginas (inicio, diseno/, software/) ----
    ('Edilson Laura · ediquin — Diseño, video, software e IA', 'Edilson Laura · ediquin — Design, video, software and AI'),
    ('Diseño y video · Edilson Laura (ediquin)', 'Design and video · Edilson Laura (ediquin)'),
    ('Software e IA agéntica · Edilson Laura (ediquin)', 'Software and agentic AI · Edilson Laura (ediquin)'),
    ('content="Portafolio de Edilson Byron Laura Mercado (ediquin), ingeniero electrónico y desarrollador full-stack. Dos caminos: diseño y video para la iglesia y marcas, y software, apps e IA agéntica. La Paz, Bolivia."',
     'content="Portfolio of Edilson Byron Laura Mercado (ediquin), electronics engineer and full-stack developer. Two paths: design and video for churches and brands, and software, apps and agentic AI. La Paz, Bolivia."'),
    ('content="Ingeniero electrónico y desarrollador full-stack: diseño y video por un lado, software, apps y agentes de IA por el otro."',
     'content="Electronics engineer and full-stack developer: design and video on one side, software, apps and AI agents on the other."'),
    ('content="Diseño gráfico y video de Edilson Laura (ediquin): afiches, escudos y uniformes para la iglesia, identidad y logos 3D, Shorts, animación y videos hechos con código. La Paz, Bolivia."',
     'content="Graphic design and video by Edilson Laura (ediquin): church posters, badges and uniforms, brand identity and 3D logos, Shorts, animation and videos made with code. La Paz, Bolivia."'),
    ('content="Afiches y piezas para la iglesia, identidad y logos 3D, Shorts y videos hechos con código."',
     'content="Church posters and pieces, brand identity and 3D logos, Shorts and videos made with code."'),
    ('content="Software de Edilson Laura (ediquin), ingeniero electrónico y desarrollador full-stack: sitios web rápidos y accesibles, apps con QR para el Ministerio Joven, skills y agentes de IA de código abierto y servidor propio. Experiencia en CodeRoad."',
     'content="Software by Edilson Laura (ediquin), electronics engineer and full-stack developer: fast, accessible websites, QR apps for Adventist Youth Ministries, open-source AI skills and agents, and a self-run server. Experience at CodeRoad."'),
    ('content="Sitios web, apps con QR, skills y agentes de IA de código abierto, y servidor propio. Experiencia en CodeRoad con Cox Automotive."',
     'content="Websites, QR apps, open-source AI skills and agents, and a self-run server. Experience at CodeRoad with Cox Automotive."'),
    ('<nav class="menu" aria-label="Caminos">', '<nav class="menu" aria-label="Paths">'),
    ('</span>Diseño y video</a>', '</span>Design and video</a>'),
    ('</span>Software e IA</a>', '</span>Software and AI</a>'),
    ('#trayectoria">Trayectoria</a>', '#trayectoria">Experience</a>'),
    ('nativzar-mj/">Nativzar MJ</a>', 'nativzar-mj/" hreflang="es">Nativzar MJ</a>'),
    ('nativzar-mj/privacidad.html">Privacidad</a>', 'nativzar-mj/privacidad.html" hreflang="es">Privacy (Spanish)</a>'),
    ('nativzar-mj/terminos.html">Términos</a>', 'nativzar-mj/terminos.html" hreflang="es">Terms (Spanish)</a>'),

    # inicio: héroe y caminos
    ('<dt>Apps y herramientas</dt>', '<dt>Apps and tools</dt>'),
    ('<figcaption>Agente de IA</figcaption>', '<figcaption>AI agent</figcaption>'),
    ('emblema: C1\npañoleta: GM\n<span class="ok">✓ correcto</span>', 'emblem: C1\nscarf: GM\n<span class="ok">✓ correct</span>'),
    ('DISEÑO · VIDEO · SOFTWARE · IA · ', 'DESIGN · VIDEO · SOFTWARE · AI · '),
    ('<span>Afiches</span><span>Identidad de marca</span><span>Logos 3D</span><span>Shorts</span><span>Animación</span><span>Sitios web</span><span>Apps</span><span>Agentes de IA</span><span>Servidor propio</span><span>Figma · aprendiendo</span>',
     '<span>Posters</span><span>Brand identity</span><span>3D logos</span><span>Shorts</span><span>Animation</span><span>Websites</span><span>Apps</span><span>AI agents</span><span>Own server</span><span>Figma · learning</span>'),
    ('<p class="pre">Mi trabajo</p>', '<p class="pre">My work</p>'),
    ('<h2 id="caminos-t">Dos caminos. <em>Elige el tuyo.</em></h2>', '<h2 id="caminos-t">Two paths. <em>Pick yours.</em></h2>'),
    ('<p>El diseño y la ingeniería se apoyan entre sí, pero cada uno tiene su propia página con proyectos reales. Entra por el que te interesa.</p>',
     '<p>Design and engineering support each other, but each one has its own page with real projects. Go in through the one you care about.</p>'),
    ('</span>Para iglesias, marcas y redes</p>', '</span>For churches, brands and social media</p>'),
    ('href="diseno/">Diseño y video</a>', 'href="diseno/">Design and video</a>'),
    ('Ver diseño y video <svg', 'See design and video <svg'),
    ('<span class="ok">✓</span> 168 pruebas · 0 fallas', '<span class="ok">✓</span> 168 tests · 0 failures'),
    ('<span class="ok">✓</span> emblemas correctos', '<span class="ok">✓</span> correct emblems'),
    ('</span>Para equipos y proyectos técnicos</p>', '</span>For teams and technical projects</p>'),
    ('href="software/">Software e IA agéntica</a>', 'href="software/">Software and agentic AI</a>'),
    ('Ver software e IA <svg', 'See software and AI <svg'),
    ('<b>¿Algo en los dos caminos?</b> <span>AI_design_7thday es software que diseña: skills de IA que hacen afiches del Ministerio Joven con los emblemas correctos.</span> <a class="enlace" href="software/#ia">Ver el proyecto</a>',
     '<b>Something on both paths?</b> <span>AI_design_7thday is software that designs: AI skills that make Youth Ministries posters with the correct emblems.</span> <a class="enlace" href="software/#ia">See the project</a>'),
    ('<p>Afiches, un video, un sitio web, una app o un flujo con agentes de IA. Cuéntame qué necesitas y te respondo con una propuesta clara.</p>',
     '<p>Posters, a video, a website, an app or an AI agent workflow. Tell me what you need and I\'ll reply with a clear proposal. I work in Spanish and English.</p>'),

    # cabeza de las páginas
    ('<nav class="migas" aria-label="Ruta"><a href="../">Inicio</a>', '<nav class="migas" aria-label="Breadcrumb"><a href="../">Home</a>'),
    ('<span aria-current="page">Diseño y video</span>', '<span aria-current="page">Design and video</span>'),
    ('<span aria-current="page">Software e IA</span>', '<span aria-current="page">Software and AI</span>'),
    ('<p class="pre">Camino 01</p>', '<p class="pre">Path 01</p>'),
    ('<p class="pre">Camino 02</p>', '<p class="pre">Path 02</p>'),
    ('<nav class="subnav" aria-label="En esta página">', '<nav class="subnav" aria-label="On this page">'),
    ('<a href="#herramientas">Herramientas</a>', '<a href="#herramientas">Tools</a>'),
    ('<a href="#experiencia">Experiencia</a>', '<a href="#experiencia">Experience</a>'),
    ('<a href="#ia">IA agéntica</a>', '<a href="#ia">Agentic AI</a>'),
    ('>¿Buscas el lado técnico? Ver software e IA</a>', '>Looking for the technical side? See software and AI</a>'),
    ('>¿Buscas diseño? Ver diseño y video</a>', '>Looking for design? See design and video</a>'),

    # diseno/
    ('<h1 id="pag-t">Diseño y video <em>con propósito.</em></h1>', '<h1 id="pag-t">Design and video <em>with purpose.</em></h1>'),
    ('<h3>Videos hechos con código</h3>', '<h3>Videos made with code</h3>'),
    ('<p>En Kauxte ofrezco diez estilos de video que armo por código, con Remotion y Three.js, y con agentes de IA: recortes editoriales, capturas de apps en 3D, mundos isométricos, pizarrón a mano y más.</p>',
     '<p>At Kauxte I offer ten video styles that I build in code, with Remotion and Three.js, and with AI agents: editorial cut-outs, app screens in 3D, isometric worlds, hand-drawn whiteboards and more.</p>'),
    ('>Ver los diez estilos en vivo <svg', '>See all ten styles live <svg'),
    ('alt="Grabado antiguo de dos médicos en un hospital, recortado en blanco y negro"', 'alt="Old engraving of two doctors in a hospital, cut out in black and white"'),
    ('alt="Menú de la salteñería Repulgue en computadora y celular, presentado en 3D"', 'alt="The Repulgue bakery menu on a computer and a phone, shown in 3D"'),
    ('alt="Isla isométrica en 3D con una montaña nevada, un río y un bosque"', 'alt="Isometric 3D island with a snowy mountain, a river and a forest"'),
    ('alt="Dibujo a mano de una tienda, un celular con WhatsApp y un gráfico que sube"', 'alt="Hand drawing of a shop, a phone with WhatsApp and a rising chart"'),
    ('alt="Dos personajes de bloques en 3D conversando"', 'alt="Two 3D block characters talking"'),
    ('alt="Vaquita ilustrada con flores y un globo de corazón para una invitación de baby shower"', 'alt="Illustrated little cow with flowers and a heart balloon for a baby shower invitation"'),
    ('<span>Producto en vivo</span>', '<span>Live product</span>'),
    ('<span>Mundo 3D isométrico</span>', '<span>Isometric 3D world</span>'),
    ('<span>Pizarrón vivo</span>', '<span>Live whiteboard</span>'),
    ('<span>Mundo de bloques</span>', '<span>Block world</span>'),
    ('<span>Ilustración animada</span>', '<span>Animated illustration</span>'),
    ('<h3>Afiches con mi propio agente</h3><p>Creé <b>AI_design_7thday</b>, skills que le enseñan a la IA qué emblema, pañoleta y colores van en cada afiche de Conquistadores, Aventureros y Guías Mayores. <a class="enlace" href="../software/#ia">Cómo está hecho</a></p>',
     '<h3>Posters with my own agent</h3><p>I built <b>AI_design_7thday</b>, skills that teach AI which emblem, scarf and colours belong on each Pathfinder, Adventurer and Master Guide poster. <a class="enlace" href="../software/#ia">How it\'s built</a></p>'),
    ('<h2 id="herr-t">Con qué <em>diseño.</em></h2>', '<h2 id="herr-t">What I <em>design with.</em></h2>'),
    ('<h2 id="contacto-t">¿Un afiche, un logo o un video? <em>Hagámoslo bien.</em></h2>', '<h2 id="contacto-t">A poster, a logo or a video? <em>Let\'s do it right.</em></h2>'),
    ('<p>Piezas para tu iglesia, tu club o tu marca, y videos para redes. Cuéntame qué necesitas y te respondo con una propuesta clara.</p>',
     '<p>Pieces for your church, your club or your brand, and videos for social media. Tell me what you need and I\'ll reply with a clear proposal. I work in Spanish and English.</p>'),
    ('<p class="contacto-otro">¿También necesitas un sitio, una app o un agente? <a class="enlace" href="../software/">Ver software e IA</a></p>',
     '<p class="contacto-otro">Also need a website, an app or an agent? <a class="enlace" href="../software/">See software and AI</a></p>'),

    # software/
    ('<h1 id="pag-t">Software e IA agéntica, <em>probados de verdad.</em></h1>', '<h1 id="pag-t">Software and agentic AI, <em>properly tested.</em></h1>'),
    ('<p class="pagina-lead">Ingeniero electrónico (UMSA) y desarrollador full-stack. Trabajé en CodeRoad con clientes como Cox Automotive, y hoy construyo sitios, apps y agentes de IA para mi estudio Kauxte y para el Ministerio Joven.</p>',
     '<p class="pagina-lead">Electronics engineer (UMSA) and full-stack developer. I worked at CodeRoad with clients such as Cox Automotive, and today I build websites, apps and AI agents for my studio, Kauxte, and for Adventist Youth Ministries.</p>'),
    ('<p class="pre">Experiencia</p>', '<p class="pre">Experience</p>'),
    ('<h2 id="exp-t">Del circuito <em>al cliente.</em></h2>', '<h2 id="exp-t">From the circuit <em>to the client.</em></h2>'),
    ('<p class="area-intro">Vengo de la ingeniería electrónica: medir, probar y documentar. Eso mismo llevé a CodeRoad, al aula y a mis propios proyectos.</p>',
     '<p class="area-intro">I come from electronics engineering: measure, test and document. I brought the same habits to CodeRoad, to the classroom and to my own projects.</p>'),
    ('<p>Sitios y experiencias digitales automotrices para clientes como <b>Cox Automotive</b>: implementación, QA y validación de migraciones, en inglés y en contacto directo con el cliente.</p>',
     '<p>Automotive websites and digital experiences for clients such as <b>Cox Automotive</b>: implementation, QA and migration validation, in English and working directly with the client.</p>'),
    ('TechStar of the Month · Customer Success Legend · sept. 2025', 'TechStar of the Month · Customer Success Legend · Sept. 2025'),
    ('<h3>Docente universitario · UAB</h3><p>Arquitectura de Computadoras, Sistemas Digitales I y II y Bases de Datos I, con materiales por competencias e IA en clase.</p>',
     '<h3>University lecturer · UAB</h3><p>Computer Architecture, Digital Systems I and II and Database Systems I, with competency-based materials and AI in class.</p>'),
    ('<h3>Backend de «PASY Mascotas»</h3><p>App web de código abierto para adoptar mascotas: base de datos, backend en PHP y MySQL y despliegue en la nube. <a class="enlace" href="https://github.com/ediquin/pasy" target="_blank" rel="noopener">Ver el código</a></p></li>',
     '<h3>Backend for «PASY Mascotas»</h3><p>An open-source web app for pet adoption: database, PHP and MySQL backend and cloud deployment. <a class="enlace" href="https://github.com/ediquin/pasy" target="_blank" rel="noopener">See the code</a></p></li>'),
    ('<h3>Proyecto de grado · UMSA</h3><p>Sistema de asistencia biométrico con IoT y su web de reportes para el Instituto de Electrónica Aplicada.</p>',
     '<h3>Degree project · UMSA</h3><p>A biometric IoT attendance system and its reporting website for the Institute of Applied Electronics.</p>'),
    ('>Ver la trayectoria completa</a>', '>See my full experience</a>'),
    ('<h2 id="web-t">Rápidos, accesibles <em>y probados.</em></h2>', '<h2 id="web-t">Fast, accessible <em>and tested.</em></h2>'),
    ('<p class="area-intro">Escribo HTML, CSS y JavaScript propios, sin plantillas pesadas, en español e inglés. Los publico en mi propio servidor detrás de Cloudflare y los reviso con pruebas automáticas de accesibilidad y rendimiento antes de entregarlos.</p>',
     '<p class="area-intro">I write my own HTML, CSS and JavaScript, without heavy templates, in Spanish and English. I publish them on my own server behind Cloudflare and check them with automated accessibility and performance tests before delivery.</p>'),
    ('<h2 id="apps-t">Software que ya usan <em>los clubes.</em></h2>', '<h2 id="apps-t">Software the clubs <em>already use.</em></h2>'),
    ('<p class="area-intro">Herramientas para el Ministerio Joven que nacieron de problemas reales: puntuar un camporí sin señal, validar un certificado o revisar actas antes de registrarlas.</p>',
     '<p class="area-intro">Tools for Adventist Youth Ministries that grew out of real problems: scoring a camporee with no signal, validating a certificate or checking records before they are filed.</p>'),
    ('<p class="estado">Android · prueba abierta en revisión</p>', '<p class="estado">Android · open testing in review</p>'),
    ('<p>App para clubes de Conquistadores y Aventureros: asistencia, clases, devocionales, camporís con QR y actas.</p>',
     '<p>An app for Pathfinder and Adventurer clubs: attendance, classes, devotionals, QR camporees and records.</p>'),
    ('<li>Lector QR</li>', '<li>QR reader</li>'),
    ('>Ver la app</a>', '>See the app</a>'),
    ('<p class="estado">Usada en el Camporí de Aventureros</p>', '<p class="estado">Used at the Adventurer Camporee</p>'),
    ('<p>App web instalable con stickers QR únicos para puntuar a los clubes desde el celular, incluso sin señal.</p>',
     '<p>An installable web app with unique QR stickers to score clubs from a phone, even with no signal.</p>'),
    ('<li>App web instalable</li>', '<li>Installable web app</li>'),
    ('<li>Sin conexión</li>', '<li>Offline</li>'),
    ('>Ver el código <svg', '>See the code <svg'),
    ('<p class="estado">En uso en cursos de directivas</p>', '<p class="estado">In use in leadership courses</p>'),
    ('<h3>Certificados con QR</h3>', '<h3>QR certificates</h3>'),
    ('<p>Genera certificados por lotes, cada uno con un QR que lleva a una página pública para comprobar que es auténtico.</p>',
     '<p>Generates certificates in batches, each with a QR code that leads to a public page to check it is authentic.</p>'),
    ('>Verificar un certificado <svg', '>Verify a certificate <svg'),
    ('<p class="estado">Portal web activo</p>', '<p class="estado">Live web portal</p>'),
    ('<h3>Actas con QR</h3>', '<h3>QR records</h3>'),
    ('<p>Consulta pública de integridad y aprobación versionada de actas de especialidades y clases por cinco cargos.</p>',
     '<p>Public integrity checks and versioned approval of honor and class records by five officers.</p>'),
    ('<li>Versiones</li>', '<li>Versioning</li>'),
    ('>Abrir el portal <svg', '>Open the portal <svg'),
    ('<p class="estado">Disponible · gratis</p>', '<p class="estado">Available · free</p>'),
    ('<h3>Pósters en PDF</h3>', '<h3>PDF posters</h3>'),
    ('<p>Convierte una imagen en un póster grande repartido en hojas carta, oficio o A4, con marcas de corte. Todo pasa en el navegador: la imagen no se sube.</p>',
     '<p>Turns an image into a large poster split across letter, legal or A4 sheets, with crop marks. Everything happens in the browser: the image is never uploaded.</p>'),
    ('<li>Sin servidor</li>', '<li>No server</li>'),
    ('>Abrir el impresor <svg', '>Open the printer <svg'),
    ('<p class="estado">En desarrollo</p>', '<p class="estado">In development</p>'),
    ('<h3>Automatizador SGC</h3>', '<h3>SGC automation</h3>'),
    ('<p>Prepara y revisa actas de especialidades, clases e Insignia de Excelencia antes de registrarlas en el SGC, con pruebas automáticas.</p>',
     '<p>Prepares and checks honor, class and Excellence Award records before they are filed in the SGC, with automated tests.</p>'),
    ('<li>Importador</li>', '<li>Importer</li>'),
    ('<li>Pruebas automáticas</li>', '<li>Automated tests</li>'),
    ('<p class="apps-mas">También: <a class="enlace" href="https://ediquin.github.io/curson_virtual_sgc/" target="_blank" rel="noopener">Curso virtual SGC</a> para capacitar líderes, y acceso web para <a class="enlace" href="https://nativzar.duckdns.org/jurado/" target="_blank" rel="noopener">jurados y evaluadores</a> de eventos.</p>',
     '<p class="apps-mas">Also: an <a class="enlace" href="https://ediquin.github.io/curson_virtual_sgc/" target="_blank" rel="noopener">SGC online course</a> to train leaders, and web access for event <a class="enlace" href="https://nativzar.duckdns.org/jurado/" target="_blank" rel="noopener">judges and evaluators</a>.</p>'),
    ('<p class="pre">IA agéntica</p>', '<p class="pre">Agentic AI</p>'),
    ('<h2 id="ia-t">Agentes que saben <em>lo que no deben inventar.</em></h2>', '<h2 id="ia-t">Agents that know <em>what not to make up.</em></h2>'),
    ('<p class="area-intro">Trabajo a diario con agentes de IA, y escribo las reglas que los hacen confiables: qué consultar antes de actuar, qué verificar al terminar y cuándo detenerse.</p>',
     '<p class="area-intro">I work with AI agents every day, and I write the rules that make them reliable: what to check before acting, what to verify when done and when to stop.</p>'),
    ('<span class="c"># 1. Descarga la skill</span>', '<span class="c"># 1. Download the skill</span>'),
    ('<span class="c"># 2. Pide a tu asistente de IA:</span>\n«Haz un afiche para la investidura\n de Conquistadores del club Central,\n sábado 14 de marzo, con el emblema C1.»',
     '<span class="c"># 2. Ask your AI assistant:</span>\n«Make a poster for the Pathfinder\n investiture of club Central,\n Saturday 14 March, with emblem C1.»'),
    ('<span class="ok">✓</span> emblema C1 · pañoleta correcta · 300 ppp', '<span class="ok">✓</span> emblem C1 · correct scarf · 300 dpi'),
    ('<p class="pre">Proyecto propio · Código abierto (MIT)</p>', '<p class="pre">My own project · Open source (MIT)</p>'),
    ('<p>Skills para Claude Code y Codex que diseñan afiches, cartillas y certificados del Ministerio Joven. Le enseñan al asistente qué emblema va en cada caso, cómo se ve cada pañoleta y qué no debe inventar.</p>',
     '<p>Skills for Claude Code and Codex that design Youth Ministries posters, cards and certificates. They teach the assistant which emblem goes where, what each scarf looks like and what it must not make up.</p>'),
    ('<li><b>afiches-iasd</b>: afiches y moldes de certificados en alta resolución</li>', '<li><b>afiches-iasd</b>: high-resolution posters and certificate templates</li>'),
    ('<li><b>cartillas-iasd</b>: cartillas en PDF con espacios reales para stickers QR</li>', '<li><b>cartillas-iasd</b>: PDF cards with real spaces for QR stickers</li>'),
    ('<li><b>reparar-simbolos-iasd</b>: corrige solo el emblema que salió mal</li>', '<li><b>reparar-simbolos-iasd</b>: fixes only the emblem that came out wrong</li>'),
    ('<p>Por dentro hay una ontología de símbolos y reglas (qué emblema va con cada club y clase) y un catálogo de referencias que el agente consulta antes de dibujar.</p>',
     '<p>Inside there is an ontology of symbols and rules (which emblem goes with each club and class) and a reference catalogue the agent checks before drawing.</p>'),
    ('>Ver en GitHub <svg', '>See it on GitHub <svg'),
    ('<h3>Desarrollo con agentes</h3><p>Construyo con <b>Claude Code</b>, Codex y Cursor: escribo skills propias, reviso lo que hacen con pruebas automáticas y coordino varios agentes en paralelo.</p>',
     '<h3>Building with agents</h3><p>I build with <b>Claude Code</b>, Codex and Cursor: I write my own skills, check their work with automated tests and coordinate several agents in parallel.</p>'),
    ('<h3>Flujos y automatización</h3><p>Agentes con <b>LangGraph</b>, CrewAI y n8n. Cursos de Anthropic (Model Context Protocol, Claude Code in Action) y hackatones de IA agéntica.</p>',
     '<h3>Workflows and automation</h3><p>Agents with <b>LangGraph</b>, CrewAI and n8n. Anthropic courses (Model Context Protocol, Claude Code in Action) and agentic AI hackathons.</p>'),
    ('<h3>Video por código</h3><p>Skills que arman videos con <b>Remotion</b> y Three.js. De ahí salen los diez estilos de video de Kauxte. <a class="enlace" href="../diseno/#video">Verlos</a></p>',
     '<h3>Video in code</h3><p>Skills that build videos with <b>Remotion</b> and Three.js. That is where Kauxte\'s ten video styles come from. <a class="enlace" href="../diseno/#video">See them</a></p>'),
    ('<h2 id="srv-t">Mi propio servidor, <em>cuidado como producción.</em></h2>', '<h2 id="srv-t">My own server, <em>run like production.</em></h2>'),
    ('<p class="area-intro">Mis sitios y demos corren en un servidor Linux que administro yo, con Cloudflare delante. Lo trato como un entorno de producción.</p>',
     '<p class="area-intro">My websites and demos run on a Linux server I manage myself, with Cloudflare in front. I treat it as a production environment.</p>'),
    ('<h3>Aislado</h3><p>Cada servicio público vive en su propia máquina virtual, separado de los datos privados.</p>',
     '<h3>Isolated</h3><p>Each public service lives in its own virtual machine, away from private data.</p>'),
    ('<h3>Con versiones</h3><p>Cada publicación tiene su versión y se puede revertir en un paso.</p>',
     '<h3>Versioned</h3><p>Every release has its own version and can be rolled back in one step.</p>'),
    ('<h3>Probado</h3><p>Antes de publicar, más de 160 pruebas revisan encabezados de seguridad, enlaces y rendimiento.</p>',
     '<h3>Tested</h3><p>Before publishing, more than 160 tests check security headers, links and performance.</p>'),
    ('<h3>Respaldado</h3><p>Respaldos con restauración comprobada y parches de seguridad al día.</p>',
     '<h3>Backed up</h3><p>Backups with tested restores, and security patches kept up to date.</p>'),
    ('<h2 id="herr-t">Con qué <em>construyo.</em></h2>', '<h2 id="herr-t">What I <em>build with.</em></h2>'),
    ('<h3>Datos y nube</h3>', '<h3>Data and cloud</h3>'),
    ('<h3>IA y agentes</h3>', '<h3>AI and agents</h3>'),
    ('<h2 id="contacto-t">¿Un sitio, una app o un agente? <em>Construyámoslo bien.</em></h2>', '<h2 id="contacto-t">A website, an app or an agent? <em>Let\'s build it right.</em></h2>'),
    ('<p>Cuéntame el problema que quieres resolver y te respondo con una propuesta clara: alcance, tecnología y plazos. Trabajo en español e inglés.</p>',
     '<p>Tell me the problem you want to solve and I\'ll reply with a clear proposal: scope, technology and timeline. I work in Spanish and English.</p>'),
    ('<p class="contacto-otro">¿También necesitas afiches o video? <a class="enlace" href="../diseno/">Ver diseño y video</a></p>',
     '<p class="contacto-otro">Also need posters or video? <a class="enlace" href="../diseno/">See design and video</a></p>'),
    ('<a class="saltar" href="#contenido">Saltar al contenido</a>', '<a class="saltar" href="#contenido">Skip to content</a>'),
    ('href="#contacto">Escríbeme</a>', 'href="#contacto">Contact me</a>'),

    # héroe
    ('<p class="heroe-lead">Hice sitios para clientes como <strong>Cox Automotive</strong> en CodeRoad y enseñé en la universidad. Hoy uno la ingeniería con el diseño: <strong>afiches, identidades, videos, sitios web y flujos con agentes de IA</strong>, cuidando que cada pieza se vea bien y funcione.</p>',
     '<p class="heroe-lead">I built websites for clients such as <strong>Cox Automotive</strong> at CodeRoad and taught at university. Today I bring engineering and design together: <strong>posters, brand identities, videos, websites and AI agent workflows</strong>, making sure every piece looks good and works.</p>'),
    ('>Ver mi trabajo <svg', '>See my work <svg'),
    ('href="#contacto">Hablemos</a>', 'href="#contacto">Let\'s talk</a>'),
    ('<dt>Videos en YouTube</dt>', '<dt>YouTube videos</dt>'),
    ('<dt>Sitios publicados</dt>', '<dt>Websites live</dt>'),
    ('<dt>Piezas para la iglesia</dt>', '<dt>Church design pieces</dt>'),
    ('aria-label="Muestras de mi trabajo"', 'aria-label="Samples of my work"'),
    ('alt="Edilson Laura, retrato recortado sin fondo"', 'alt="Edilson Laura, cut-out portrait"'),
    ('<figcaption>Afiche</figcaption>', '<figcaption>Poster</figcaption>'),
    ('alt="Miniatura del Short «Dijeron que Salomón se equivocó»"', 'alt="Thumbnail of the Short «They said Solomon was wrong»"'),
    ('alt="Portada del sitio kauxte.com"', 'alt="Home page of kauxte.com"'),

    # índice

    # 01 diseño
    ('<h2 id="diseno-t">Piezas que se <em>entienden</em> de un vistazo.</h2>', '<h2 id="diseno-t">Pieces you <em>understand</em> at a glance.</h2>'),
    ('<p class="area-intro">Jerarquía clara, contraste que se lee en un celular y una paleta que se repite en todo: así diseño afiches para eventos, identidades completas y logos que también viven en 3D.</p>',
     '<p class="area-intro">Clear hierarchy, contrast that reads on a phone and one palette used everywhere: that is how I design event posters, complete identities and logos that also live in 3D.</p>'),
    ('Afiche de la especialidad de Informática Programable con Edilson como Guía Mayor', 'Programmable Computing honor poster featuring Edilson as a Master Guide'),
    ('Afiche de la especialidad de Arqueología Bíblica', 'Biblical Archaeology honor poster'),
    ('Afiche de la especialidad de Coleccionista con parches reales', 'Collector honor poster with real patches'),
    ('<h3>Afiches de especialidades</h3>', '<h3>Honor posters</h3>'),
    ('<p>Serie para clubes de Conquistadores: un mismo sistema (título grande, emblema al centro, fecha en placa) que cambia de textura según el tema. Toca un afiche para verlo grande.</p>',
     '<p>A series for Pathfinder clubs: one system (large title, emblem in the centre, date on a plaque) that changes texture with each topic. Tap a poster to see it large.</p>'),
    ('alt="Logo completo de Kauxte by ediquin sobre fondo verde"', 'alt="Full Kauxte by ediquin logo on a green background"'),
    ('<h3>Identidad de Kauxte</h3>', '<h3>Kauxte identity</h3>'),
    ('<p>Logo <b>&gt;e:</b>, paleta verde y dorada, tipografía, íconos y banners para redes y GitHub.</p>',
     '<p>The <b>&gt;e:</b> logo, green and gold palette, typography, icons and banners for social media and GitHub.</p>'),
    ('Logo de Nativzar en 3D: una montaña de bloques de roca con un sendero verde angosto que la rodea en espiral hasta la cruz',
     '3D Nativzar logo: a mountain of rock blocks with a narrow green path that spirals around it up to the cross'),
    ('<p class="montana3d-pista" aria-hidden="true">Arrastra para girar</p>', '<p class="montana3d-pista" aria-hidden="true">Drag to rotate</p>'),
    ('data-montana3d-girar hidden>Girar 360°</button>', 'data-montana3d-girar hidden>Spin 360°</button>'),
    ('alt="Logo oficial de Nativzar: montaña, sendero verde en zigzag, cruz y el nombre NATIVZAR"',
     'alt="Official Nativzar logo: mountain, green zigzag path, cross and the name NATIVZAR"'),
    ('<h3>Nativzar: del logo al 3D</h3>', '<h3>Nativzar: from logo to 3D</h3>'),
    ('<p>El logo oficial (abajo a la izquierda) convertido en una montaña 3D con Three.js. Arrástrala para verla por todos lados.</p>',
     '<p>The official logo (bottom left) turned into a 3D mountain with Three.js. Drag it to see it from every side.</p>'),
    ('alt="Banner de Kauxte para GitHub: Ingeniería limpia. Diseño a medida."', 'alt="Kauxte GitHub banner: Clean engineering. Tailored design."'),
    ('<h3>Banners y piezas para redes</h3>', '<h3>Banners and social media pieces</h3>'),
    ('<p>Cada formato con su propia composición, no un recorte del anterior.</p>', '<p>Each format gets its own layout, not a crop of the last one.</p>'),

    # 01 iglesia
    ('<p class="pre">Para la iglesia · Conquistadores y Ministerio Joven, MBON</p>', '<p class="pre">For the church · Pathfinders and Youth Ministries, MBON</p>'),
    ('<h3>Series, escudos y eventos <em>con un flujo propio de IA.</em></h3>', '<h3>Series, badges and events <em>with my own AI workflow.</em></h3>'),
    ('<p>Diseño con un agente que conoce los emblemas, pañoletas y uniformes oficiales, y que repara los símbolos cuando la IA los deforma. Así una serie entera sale coherente y fiel a la identidad del club.</p>',
     '<p>I design with an agent that knows the official emblems, scarves and uniforms, and repairs the symbols when the AI distorts them. That way a whole series comes out consistent and true to the club\'s identity.</p>'),
    ('aria-label="Serie Semana de la Pañoleta"', 'aria-label="Scarf Week series"'),
    ('Semana de la Pañoleta, desafío 1: Disciplina y civismo', 'Scarf Week, challenge 1: Discipline and civic duty'),
    ('Semana de la Pañoleta, desafío 2: Fe y oración', 'Scarf Week, challenge 2: Faith and prayer'),
    ('Semana de la Pañoleta, desafío 3: Comparte esperanza', 'Scarf Week, challenge 3: Share hope'),
    ('Semana de la Pañoleta, desafío 4: Generosidad en acción', 'Scarf Week, challenge 4: Generosity in action'),
    ('Semana de la Pañoleta, desafío 5: Gratitud en familia', 'Scarf Week, challenge 5: Gratitude as a family'),
    ('Semana de la Pañoleta, desafío 6: Identidad conquistadora', 'Scarf Week, challenge 6: Pathfinder identity'),
    ('Semana de la Pañoleta, desafío 7: Amistad entre clubes', 'Scarf Week, challenge 7: Friendship between clubs'),
    ('<span>01 · Disciplina y civismo</span>', '<span>01 · Discipline and civic duty</span>'),
    ('<span>02 · Fe y oración</span>', '<span>02 · Faith and prayer</span>'),
    ('<span>03 · Comparte esperanza</span>', '<span>03 · Share hope</span>'),
    ('<span>04 · Generosidad en acción</span>', '<span>04 · Generosity in action</span>'),
    ('<span>05 · Gratitud en familia</span>', '<span>05 · Gratitude as a family</span>'),
    ('<span>06 · Identidad conquistadora</span>', '<span>06 · Pathfinder identity</span>'),
    ('<span>07 · Amistad entre clubes</span>', '<span>07 · Friendship between clubs</span>'),
    ('<figcaption><b>Semana de la Pañoleta · 7 desafíos.</b> Una ilustración por día con el mismo estilo, marco y jerarquía. Toca un afiche para verlo grande.</figcaption>',
     '<figcaption><b>Scarf Week · 7 challenges.</b> One illustration a day with the same style, frame and hierarchy. The posters are in Spanish. Tap one to see it large.</figcaption>'),
    ('Parche de la Convención 2026 de la MBON: un niño orando sobre el mundo, con los emblemas de Aventureros, JA, Música y Conquistadores',
     'Patch for the MBON 2026 Convention: a boy praying over the world, with the Adventurers, Youth, Music and Pathfinders emblems'),
    ('Logo CEAD Liderazgo con dos conquistadores sobre una montaña', 'CEAD Leadership logo with two Pathfinders on a mountain'),
    ('Escudo del Curso de GMM y GMMA con el Illimani', 'Badge for the GMM and GMMA course with Mount Illimani'),
    ('<h4>Escudos y parches</h4><p>Insignias para cursos y campamentos, pensadas para bordarse: pocos colores, borde grueso y texto que se lee a 8 cm.</p>',
     '<h4>Badges and patches</h4><p>Badges for courses and camps, made to be embroidered: few colours, a thick border and text you can read at 8 cm.</p>'),
    ('Afiche de la excursión del Día Mundial del Conquistador', 'Poster for the World Pathfinder Day hike'),
    ('Afiche de la Recepción de Sábado del Día Mundial del Conquistador', 'Poster for the Sabbath welcome on World Pathfinder Day'),
    ('Afiche del Día Mundial del Conquistador del Club Central', 'Club Central poster for World Pathfinder Day'),
    ('Afiche oficial del Curso de Entrenamiento Básico de Directivas de la MBON, enero de 2026', 'Official poster for the MBON Basic Leadership Training Course, January 2026'),
    ('<h4>Flyers de actividades</h4><p>Excursiones, recepciones, celebraciones y cursos, listos para WhatsApp el mismo día: fecha, hora y lugar primero.</p>',
     '<h4>Activity flyers</h4><p>Outings, receptions, celebrations and courses, ready for WhatsApp the same day: date, time and place first.</p>'),
    ('Polera del Club Central, frente y espalda: plumas azules y verdes, el león y el escudo del club', 'Club Central T-shirt, front and back: blue and green feathers, the lion and the club crest'),
    ('<h4>Uniformes</h4><p>«Trazo andino», para coordinadores de la MBON en el VI Camporí Sudamericano: la cordillera y el Illimani como franja, con el lago y la canoa al frente. Y la polera del Club Central, con plumas y el león del club. Desliza para ver cada una.</p>',
     '<h4>Uniforms</h4><p>«Trazo andino», for MBON coordinators at the 6th South American Camporee: the Andes and Mount Illimani as a stripe, with the lake and a canoe at the front. And the Club Central T-shirt, with feathers and the club lion. Swipe to see each one.</p>'),
    ('Polera «Trazo andino» para coordinadores de la MBON, frente y espalda, como prenda real', '«Trazo andino» T-shirt for MBON coordinators, front and back, as a real garment'),
    ('aria-label="Diseño anterior"', 'aria-label="Previous design"'),
    ('aria-label="Diseño siguiente"', 'aria-label="Next design"'),
    ('aria-label="Escena animada en 3D: Elías en la cueva del monte Horeb mientras pasan un viento que rompe las peñas, un terremoto y un fuego"',
     'aria-label="3D animated scene: Elijah in the cave on Mount Horeb as a rock-shattering wind, an earthquake and a fire pass by"'),
    ('<figcaption><b>Elías en el monte Horeb.</b> Escena animada en Blender para el canal Nativzar (1 Reyes 19:11-12): el viento, el terremoto y el fuego pasan rápido, con la cámara alternando el monte entero y Elías de cerca.</figcaption>',
     '<figcaption><b>Elijah on Mount Horeb.</b> A scene animated in Blender for the Nativzar channel (1 Kings 19:11-12): the wind, the earthquake and the fire pass quickly, the camera cutting between the whole mountain and Elijah up close.</figcaption>'),
    ('aria-label="Diseños de indumentaria"', 'aria-label="Apparel designs"'),

    # 02 video
    ('<h2 id="video-t">Compartir el Mensaje, <em>un video a la vez.</em></h2>', '<h2 id="video-t">Sharing the Message, <em>one video at a time.</em></h2>'),
    ('<p class="area-intro">Escribo el guion, grabo o genero la voz, edito, animo y subtitulo. La serie <b>«Escrito antes de ser descubierto»</b> del canal Nativzar ya tiene siete capítulos.</p>',
     '<p class="area-intro">I write the script, record or generate the voice, edit, animate and add subtitles. The Nativzar channel series <b>«Written before it was discovered»</b> already has seven episodes (in Spanish).</p>'),
    ('<span class="chip">Cap. 7 · Nuevo</span><b>Dijeron que Salomón se equivocó con las hormigas</b><span>Proverbios 6:6–8 · 2:55</span>',
     '<span class="chip">Ep. 7 · New</span><b>They said Solomon was wrong about ants</b><span>Proverbs 6:6–8 · 2:55</span>'),
    ('<span class="chip">Cap. 6</span><b>¿Curar sacando sangre?</b><span>Levítico 17:11 · 2:51</span>',
     '<span class="chip">Ep. 6</span><b>Healing by drawing blood?</b><span>Leviticus 17:11 · 2:51</span>'),
    ('<span class="chip">Cap. 4</span><b>¿Quién inventó la cuarentena?</b><span>Levítico 13 · 1:46</span>',
     '<span class="chip">Ep. 4</span><b>Who invented quarantine?</b><span>Leviticus 13 · 1:46</span>'),
    ('<span class="chip">Cap. 3</span><b>¿Senderos dentro del mar?</b><span>Salmos 8:8 · 1:36</span>',
     '<span class="chip">Ep. 3</span><b>Paths in the sea?</b><span>Psalm 8:8 · 1:36</span>'),
    ('<span class="chip">Cap. 2</span><b>Agua Viva: el secreto de la higiene</b><span>Levítico 15:13 · 1:30</span>',
     '<span class="chip">Ep. 2</span><b>Living water: the secret of hygiene</b><span>Leviticus 15:13 · 1:30</span>'),
    ('<span class="chip">Cap. 1</span><b>¿Por qué el mar nunca se llena?</b><span>Eclesiastés 1:7 · 1:41</span>',
     '<span class="chip">Ep. 1</span><b>Why is the sea never full?</b><span>Ecclesiastes 1:7 · 1:41</span>'),
    ('<span class="chip">Reflexión</span><b>El camino de la vida</b><span>Mateo 7:13–14 · 0:53</span>',
     '<span class="chip">Reflection</span><b>The path of life</b><span>Matthew 7:13–14 · 0:53</span>'),
    ('<span class="sr-only">(abre YouTube)</span>', '<span class="sr-only">(opens YouTube)</span>'),
    ('aria-label="Shorts anteriores"', 'aria-label="Previous Shorts"'),
    ('aria-label="Shorts siguientes"', 'aria-label="Next Shorts"'),
    ('>Todo el canal en YouTube <svg', '>The whole channel on YouTube <svg'),
    ('aria-label="Animación de Kauxte: de la idea a la web, al video y al crecimiento"', 'aria-label="Kauxte animation: from the idea to the website, the video and growth"'),
    ('aria-label="Pausar la animación"', 'aria-label="Pause the animation"'),
    ('<figcaption><b>Animación de marca para Kauxte.</b> Cuatro tomas generadas con Higgsfield, unidas y editadas en una sola historia de 20 s.</figcaption>',
     '<figcaption><b>Brand animation for Kauxte.</b> Four shots generated with Higgsfield, cut together into one 20-second story.</figcaption>'),
    ('<h3>Cómo edito un video</h3>', '<h3>How I edit a video</h3>'),
    ('<li><b>Guion y ritmo.</b> Un gancho en los primeros segundos y una idea por escena.</li>', '<li><b>Script and pacing.</b> A hook in the first seconds and one idea per scene.</li>'),
    ('<li><b>Voz.</b> Grabada o sintetizada, limpia y con buena dicción.</li>', '<li><b>Voice.</b> Recorded or synthesised, clean and clearly spoken.</li>'),
    ('<li><b>Montaje.</b> Cortes al ritmo de la voz y la música, en Kdenlive o DaVinci Resolve.</li>', '<li><b>Editing.</b> Cuts on the rhythm of the voice and music, in Kdenlive or DaVinci Resolve.</li>'),
    ('<li><b>Animación.</b> Motion graphics por código con Remotion, y 3D con Blender o Three.js.</li>', '<li><b>Animation.</b> Motion graphics in code with Remotion, and 3D with Blender or Three.js.</li>'),
    ('<li><b>Cierre.</b> Subtítulos, miniatura propia y versiones para cada red.</li>', '<li><b>Finishing.</b> Subtitles, a custom thumbnail and versions for each platform.</li>'),
    ('>Ver el capítulo largo (4:03) <svg', '>Watch the long episode (4:03) <svg'),

    # 03 foto
    ('<h2 id="foto-t">La foto correcta, <em>bien tratada.</em></h2>', '<h2 id="foto-t">The right photo, <em>well treated.</em></h2>'),
    ('<p class="area-intro">No solo recorto: integro personas y objetos reales a un diseño con la misma luz, color y sombra, y dejo cada pieza lista para imprimir, para miniatura o para una web liviana.</p>',
     '<p class="area-intro">I don\'t just cut photos out: I build real people and objects into a design with matching light, colour and shadow, and prepare each piece for print, for a thumbnail or for a lightweight website.</p>'),
    ('Afiche de Informática Programable con Edilson como Guía Mayor', 'Programmable Computing poster featuring Edilson as a Master Guide'),
    ('<figcaption><b>Foto integrada.</b> Mi foto como expositor, con la pañoleta de Guía Mayor, unida al fondo tecnológico con la misma luz azul y el parche al frente.</figcaption>',
     '<figcaption><b>Photo built into the design.</b> My photo as the speaker, wearing the Master Guide scarf, blended into the tech background with the same blue light and the patch in front.</figcaption>'),
    ('Afiche de Coleccionista compuesto con fotos reales de parches', 'Collector poster composed from real photos of patches'),
    ('<figcaption><b>Fotomontaje.</b> Parches reales fotografiados, recortados uno por uno e integrados con sombra y luz comunes.</figcaption>',
     '<figcaption><b>Photo composite.</b> Real patches photographed, cut out one by one and blended with shared light and shadow.</figcaption>'),
    ('alt="Miniatura del Short sobre la sangría"', 'alt="Thumbnail of the Short about bloodletting"'),
    ('alt="Miniatura del Short sobre los senderos del mar"', 'alt="Thumbnail of the Short about the paths of the sea"'),
    ('alt="Miniatura del Short sobre el agua viva"', 'alt="Thumbnail of the Short about living water"'),
    ('<figcaption><b>Miniaturas.</b> Imagen, tipografía y color pensados para leerse en el tamaño de una uña.</figcaption>',
     '<figcaption><b>Thumbnails.</b> Image, type and colour designed to read at the size of a fingernail.</figcaption>'),
    ('<h3>Qué hago con una foto</h3>', '<h3>What I do with a photo</h3>'),
    ('<li>Integrar personas y objetos a un diseño</li>', '<li>Build people and objects into a design</li>'),
    ('<li>Corrección de luz, color y balance de blancos</li>', '<li>Light, colour and white balance correction</li>'),
    ('<li>Retoque de piel y limpieza de detalles</li>', '<li>Skin retouching and clean-up</li>'),
    ('<li>Fotomontaje y composición para afiches</li>', '<li>Composites and layouts for posters</li>'),
    ('<li>Exportación para web: WebP en varios tamaños, livianas y nítidas</li>', '<li>Web export: WebP in several sizes, light and sharp</li>'),

    # 04 web
    ('alt="Portada del sitio Kauxte"', 'alt="Kauxte home page"'),
    ('<span class="sr-only">Abrir kauxte.com</span>', '<span class="sr-only">Open kauxte.com</span>'),
    ('<p class="pre">Mi estudio</p>', '<p class="pre">My studio</p>'),
    ('<p>Sitio de mis servicios de web y video, en español e inglés, con armador de presupuesto, logo 3D animado y un reproductor de video por capítulos.</p>',
     '<p>The site for my web and video services, in Spanish and English, with a quote builder, an animated 3D logo and a chaptered video player.</p>'),
    ('<dt>Rendimiento móvil</dt>', '<dt>Mobile performance</dt>'),
    ('<dt>Accesibilidad</dt>', '<dt>Accessibility</dt>'),
    ('<dt>Idiomas</dt>', '<dt>Languages</dt>'),
    ('>Visitar kauxte.com <svg', '>Visit kauxte.com <svg'),
    ('<span><b>Repulgue</b>Salteñería · menú y pedidos por WhatsApp</span>', '<span><b>Repulgue</b>Salteña bakery · menu and WhatsApp orders</span>'),
    ('<span><b>Odontología Tres Picos</b>Consultorio · servicios, equipo y primera visita</span>', '<span><b>Odontología Tres Picos</b>Dental clinic · services, team and first visit</span>'),
    ('<span><b>Puntada Kantuta</b>Bordados · catálogo y cotización</span>', '<span><b>Puntada Kantuta</b>Embroidery · catalogue and quotes</span>'),
    ('<span><b>Nativzar</b>Proyectos cristocéntricos · Shorts y logo 3D</span><em>Propio</em>', '<span><b>Nativzar</b>Christ-centred projects · Shorts and 3D logo</span><em>Mine</em>'),

    # 05 IA
    ('<h2 id="ia-t">La IA acelera. <em>El criterio decide.</em></h2>', '<h2 id="ia-t">AI speeds things up. <em>Judgement decides.</em></h2>'),
    ('<p class="area-intro">Uso la IA como parte del taller, no como atajo: genero bocetos, voces y tomas, y después elijo, corrijo y termino cada pieza con criterio de diseño.</p>',
     '<p class="area-intro">I use AI as part of the workshop, not as a shortcut: I generate drafts, voices and shots, then choose, correct and finish each piece with a designer\'s eye.</p>'),
    ('alt="Ilustración de un niño conquistador en estilo de caricatura clásica"', 'alt="Illustration of a young Pathfinder in a classic cartoon style"'),
    ('<div><h3>Imagen</h3><p>Personajes e ilustraciones con generadores de imagen, corregidos hasta respetar cada detalle del uniforme y los emblemas.</p></div>',
     '<div><h3>Image</h3><p>Characters and illustrations made with image generators, corrected until every detail of the uniform and emblems is right.</p></div>'),
    ('<h3>Video</h3><p>Tomas cinematográficas con <b>Higgsfield</b> y animación por código con Remotion.</p>', '<h3>Video</h3><p>Cinematic shots with <b>Higgsfield</b> and animation in code with Remotion.</p>'),
    ('<h3>Voz</h3><p>Narraciones con <b>ElevenLabs</b>, voz clonada propia y limpieza de audio.</p>', '<h3>Voice</h3><p>Narration with <b>ElevenLabs</b>, my own cloned voice and audio clean-up.</p>'),

    # aprendiendo
    ('<div class="fm-marco fm-a"><span>Frame · Móvil</span>', '<div class="fm-marco fm-a"><span>Frame · Mobile</span>'),
    ('<div class="fm-marco fm-b"><span>Componente · Botón</span><em>Escríbeme</em><em class="var">Escríbeme</em></div>', '<div class="fm-marco fm-b"><span>Component · Button</span><em>Contact me</em><em class="var">Contact me</em></div>'),
    ('<span>Portafolio — Figma</span>', '<span>Portfolio — Figma</span>'),
    ('</span>Ahora mismo</p>', '</span>Right now</p>'),
    ('<h2 id="figma-t">Estoy aprendiendo <em>Figma.</em></h2>', '<h2 id="figma-t">I\'m learning <em>Figma.</em></h2>'),
    ('<p>Quiero pasar del boceto al diseño de interfaz con un sistema ordenado antes de programarlo. Estoy practicando:</p>',
     '<p>I want to go from sketch to interface design with a tidy system before I code it. I\'m practising:</p>'),
    ('<li>Frames, cuadrículas y <b>auto layout</b></li>', '<li>Frames, grids and <b>auto layout</b></li>'),
    ('<li><b>Componentes</b> y variantes reutilizables</li>', '<li>Reusable <b>components</b> and variants</li>'),
    ('<li>Estilos de color y texto como sistema de diseño</li>', '<li>Colour and text styles as a design system</li>'),
    ('<li>Prototipos navegables para mostrar una idea antes de construirla</li>', '<li>Clickable prototypes to show an idea before building it</li>'),

    # herramientas
    ('<p class="pre">Herramientas</p>', '<p class="pre">Tools</p>'),
    ('<h3>Diseño</h3><ul><li>Canva</li><li>Figma <em>aprendiendo</em></li><li>Three.js (logos 3D)</li>', '<h3>Design</h3><ul><li>Canva</li><li>Figma <em>learning</em></li><li>Three.js (3D logos)</li>'),

    # trayectoria
    ('<p class="pre">Trayectoria</p>', '<p class="pre">Experience</p>'),
    ('<h2 id="tray-t">De los circuitos <em>a las pantallas.</em></h2>', '<h2 id="tray-t">From circuits <em>to screens.</em></h2>'),
    ('<p class="area-intro">Empecé diseñando placas y sistemas electrónicos, después hice sitios para clientes internacionales y enseñé en la universidad. De ahí viene mi manera de trabajar: medir, probar y cuidar que cada parte encaje.</p>',
     '<p class="area-intro">I started out designing circuit boards and electronic systems, then built websites for international clients and taught at university. That is where my way of working comes from: measure, test and make sure every part fits.</p>'),
    ('<div><h3>Ingeniería Electrónica · UMSA</h3><p>Universidad Mayor de San Andrés, La Paz, con mención en Sistemas de Computación.</p></div>',
     '<div><h3>Electronic Engineering · UMSA</h3><p>Universidad Mayor de San Andrés, La Paz, specialising in Computer Systems.</p></div>'),
    ('<h3>Pasantía y proyecto de grado</h3>', '<h3>Internship and degree project</h3>'),
    ('<p>En la pasantía diseñé y armé unos diez circuitos, del esquema a la placa: un tablero interactivo para enseñar electrónica y el control de una máquina prensadora de alimentos. Mi proyecto de grado fue un sistema de asistencia biométrico con IoT y su web de reportes para el Instituto de Electrónica Aplicada.</p>',
     '<p>During my internship I designed and assembled about ten circuits, from schematic to board: an interactive board for teaching electronics and the controller for a food pressing machine. My degree project was a biometric attendance system with IoT and a reporting website for the Institute of Applied Electronics.</p>'),
    ('alt="Diseño de una placa de circuito impreso"', 'alt="Printed circuit board design"'),
    ('alt="Circuito de control de la máquina prensadora"', 'alt="Control circuit of the pressing machine"'),
    ('alt="Lector biométrico del sistema de asistencia"', 'alt="Fingerprint reader of the attendance system"'),
    ('<div><h3>Backend de «PASY Mascotas»</h3><p>App web de código abierto para adoptar mascotas: base de datos, backend en PHP y MySQL y despliegue en la nube. <a class="enlace" href="https://github.com/ediquin/pasy" target="_blank" rel="noopener">Ver el código</a></p></div>',
     '<div><h3>Backend for «PASY Mascotas»</h3><p>An open-source web app for pet adoption: database, PHP and MySQL backend and cloud deployment. <a class="enlace" href="https://github.com/ediquin/pasy" target="_blank" rel="noopener">See the code</a></p></div>'),
    ('<p>Sitios y experiencias digitales automotrices para clientes como Cox Automotive: implementación, QA y validación de migraciones, y trato directo en inglés con los clientes. Reconocido como <b>TechStar of the Month · Customer Success Legend</b> en septiembre de 2025.</p>',
     '<p>Automotive websites and digital experiences for clients such as Cox Automotive: implementation, QA and migration validation, working directly with English-speaking clients. Named <b>TechStar of the Month · Customer Success Legend</b> in September 2025.</p>'),
    ('<div><h3>Docente universitario · UAB</h3><p>Arquitectura de Computadoras, Sistemas Digitales I y II y Bases de Datos I en la Universidad Adventista de Bolivia, con materiales por competencias e IA en clase. En 2024 terminé el Diplomado en Educación Superior Basada en Competencias.</p></div>',
     '<div><h3>University lecturer · UAB</h3><p>Computer Architecture, Digital Systems I and II and Database Systems I at Universidad Adventista de Bolivia, with competency-based materials and AI in class. In 2024 I completed a Diploma in Competency-Based Higher Education.</p></div>'),
    ('<div><h3>IA agéntica y nube</h3><p>Bootcamp de despliegue en la nube y de IA agéntica en CodeRoad, hackatones de IA agéntica, cursos de Anthropic (Model Context Protocol, Claude Code in Action) y de LangGraph.</p></div>',
     '<div><h3>Agentic AI and cloud</h3><p>Cloud deployment and agentic AI training at CodeRoad, agentic AI hackathons, and courses from Anthropic (Model Context Protocol, Claude Code in Action) and on LangGraph.</p></div>'),
    ('<div><h3>Coordinador del SGC · MBON, Kauxte y Nativzar</h3><p>Herramientas para el Ministerio Joven: un sistema para evaluar eventos y campamentos, flujos de agentes que diseñan afiches y una app para las unidades de Conquistadores. Además, mi estudio Kauxte y el canal Nativzar.</p></div>',
     '<div><h3>SGC coordinator · MBON, Kauxte and Nativzar</h3><p>Tools for Adventist Youth Ministries: a system to score events and camps, agent workflows that design posters and an app for Pathfinder units. Plus my studio, Kauxte, and the Nativzar channel.</p></div>'),
    ('<span class="linea-cuando">Iglesia</span>', '<span class="linea-cuando">Church</span>'),
    ('<div><h3>Liderazgo juvenil</h3><p>Guía Mayor investido en diciembre de 2025, director del Club de Conquistadores de 2020 a 2024 y director de Ministerio Joven en 2017.</p></div>',
     '<div><h3>Youth leadership</h3><p>Invested as a Master Guide in December 2025, Pathfinder Club director from 2020 to 2024 and Adventist Youth Ministries director in 2017.</p></div>'),
    ('<span class="linea-cuando">Ahora</span>', '<span class="linea-cuando">Now</span>'),
    ('<div><h3>Aprendiendo Figma</h3><p>Para diseñar interfaces con sistema antes de programarlas.</p></div>', '<div><h3>Learning Figma</h3><p>To design interfaces as a system before coding them.</p></div>'),

    # contacto y pie
    ('<p class="pre">Contacto</p>', '<p class="pre">Contact</p>'),
    ('<h2 id="contacto-t">¿Tienes un proyecto? <em>Hagámoslo bien.</em></h2>', '<h2 id="contacto-t">Got a project? <em>Let\'s do it right.</em></h2>'),
    ('<dialog class="visor" data-visor aria-label="Imagen ampliada">', '<dialog class="visor" data-visor aria-label="Enlarged image">'),
    ('<button class="redondo visor-cerrar" aria-label="Cerrar">', '<button class="redondo visor-cerrar" aria-label="Close">'),
]

usados = set()
for c in PAGINAS:
    s = paginas[c]
    for es, en in PARES:
        if es in s:
            s = s.replace(es, en); usados.add(es)
    # enlace de idioma, dirección canónica y og:url de cada página
    s, n = re.subn(r'<a class="idioma" href="[^"]*" hreflang="en" lang="en"><span class="sr-only">Read in English · </span>EN</a>',
                   f'<a class="idioma" href="{relativa("/es/" + c, "/" + c)}" hreflang="es" lang="es"><span class="sr-only">Leer en español · </span>ES</a>', s)
    assert n == 1, c
    s = s.replace(f'<link rel="canonical" href="{BASE}es/{c}">', f'<link rel="canonical" href="{BASE}{c}">')
    s = s.replace(f'<meta property="og:url" content="{BASE}es/{c}">', f'<meta property="og:url" content="{BASE}{c}">\n<meta property="og:locale" content="en_US">')
    paginas[c] = s

faltan = [es for es, _ in PARES if es not in usados]
if faltan:
    raise SystemExit('No encontré estos textos en ninguna página (¿cambiaron?):\n' + '\n'.join('  ' + f[:120] for f in faltan))

# 3. Aviso: texto visible que todavía parezca español
permitido = ('Edilson Byron Laura Mercado', 'Leer en español', 'Salteña', 'Misión Boliviana', 'Universidad', 'Odontología', 'PASY Mascotas', 'Trazo andino', 'Kauxte', 'kauxte', 'afiches-iasd', 'cartillas-iasd', 'reparar-simbolos-iasd', 'Camporí QR')
for c in PAGINAS:
    s = paginas[c]
    cuerpo = re.sub(r'<(script|style|svg|pre)\b.*?</\1>', '', s, flags=re.S)
    texto = re.sub(r'<[^>]+>', '\n', cuerpo)
    sospechoso = [t.strip() for t in texto.split('\n') if re.search(r'[áéíóúñ¿¡]| y | de | con | para ', t)]
    resto = [t for t in sospechoso if t and not any(p in t for p in permitido)]
    salida = RAIZ / c / 'index.html'
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(s, encoding='utf-8')
    print(f'{c or "./"}index.html escrita (inglés)')
    if resto:
        print('  Revisar, parece español:'); [print('   ·', t[:110]) for t in resto]
print(f'{len(PARES)} textos traducidos')

# 4. Direcciones viejas en/… (inglés hasta el 02/12/2026): página mínima que lleva a la nueva, con el #ancla.
for c in PAGINAS:
    destino = relativa('/' + c, '/en/' + c)
    (RAIZ / 'en' / c).mkdir(parents=True, exist_ok=True)
    (RAIZ / 'en' / c / 'index.html').write_text(f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Edilson Laura · Portfolio</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="{BASE}{c}">
<meta http-equiv="refresh" content="0; url={destino}">
<script>location.replace('{destino}' + location.hash);</script>
</head>
<body>
<p>The portfolio moved: <a href="{destino}">{BASE}{c}</a></p>
</body>
</html>
""", encoding='utf-8')
    print(f'en/{c}index.html → {destino} (redirección)')
