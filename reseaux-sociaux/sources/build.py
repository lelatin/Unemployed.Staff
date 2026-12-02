# -*- coding: utf-8 -*-
"""Génère les visuels réseaux sociaux Unemployed.Staff (HTML -> PNG/PDF via Edge headless).
Usage : python build.py            (tout)
        python build.py post-01    (un seul visuel, par nom)
Les couleurs, typos, marges et composants suivent la charte V2 (décembre 2026)."""
import os, re, sys, subprocess, pathlib

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT.parent
HTML = ROOT / 'html'
EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'

# ---------------------------------------------------------------- nuancier
C = dict(tapis='#0b6b57', profond='#06483b', ombre='#06241d', papier='#fff3dc', pastille='#f0e0bd',
         encre='#17140f', douce='#6a5f4a', dispo='#1f9d55', orange='#ff5a1f', jaune='#ffc933',
         rose='#ff7ab8', bleu='#5b8cff', menthe='#7cf0c3', citron='#e8ff4d', lilas='#a98bff', peche='#ffc9a0')
METIERS = [('DG', 'Designer graphique', '#ffb4a2'), ('PH', 'Photographe', '#ffd166'),
           ('CM', 'Cadreur-monteur', '#a0c4ff'), ('SM', 'Social media manager', '#ffc8dd'),
           ('CO', 'Community manager', '#b5e48c'), ('CC', 'Chargé de communication', '#cdb4db'),
           ('DW', 'Développeur web', '#9bdeac')]

# ---------------------------------------------------------------- logo (vecteurs du plan de travail 68)
_logo = (ROOT / 'logo' / 'logo0.svg').read_text(encoding='utf8')
_icon = (ROOT / 'logo' / 'icon4.svg').read_text(encoding='utf8')
LOGO_R = 291.6 / 57.9           # largeur / hauteur
ICON_R = 94.5 / 107.7

def _clean(svg):
    svg = re.sub(r'<\?xml[^>]*>', '', svg)
    return re.sub(r' (id|data-name)="[^"]*"', '', svg)

def logo(h, fond='tapis', style=''):
    """Logo complet, hauteur h px. Couleurs selon le fond (charte 2.2 / 2.4)."""
    word, dot, badge, chair = {
        'tapis':  (C['papier'], C['jaune'], C['orange'], C['papier']),   # point Jaune sur Tapis
        'papier': (C['encre'], C['orange'], C['encre'], C['papier']),
        'orange': (C['encre'], C['papier'], C['encre'], C['papier']),
    }[fond]
    s = _clean(_logo)
    s = (s.replace('#06483b', '@W').replace('#ffc933', '@D').replace('#ff5a1f', '@B').replace('#fff3dc', '@C')
          .replace('@W', word).replace('@D', dot).replace('@B', badge).replace('@C', chair))
    return s.replace('<svg ', f'<svg style="height:{h}px;width:{h*LOGO_R:.1f}px;display:block;{style}" ', 1)

def icon(h, badge='orange', chair='papier', style=''):
    s = _clean(_icon).replace('#ff5a1f', '@B').replace('#fff3dc', '@C')
    s = s.replace('@B', C[badge]).replace('@C', C[chair])
    return s.replace('<svg ', f'<svg style="height:{h}px;width:{h*ICON_R:.1f}px;display:block;{style}" ', 1)

# ---------------------------------------------------------------- CSS commun
CSS = """
@font-face{font-family:'Bricolage';src:url('../fonts/BricolageGrotesque[opsz,wdth,wght].ttf') format('truetype');font-weight:200 800;}
@font-face{font-family:'Mono';src:url('../fonts/DejaVuSansMono.ttf');}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:@Wpx;height:@Hpx;overflow:hidden;background:#000}
.art{position:relative;width:@Wpx;height:@Hpx;overflow:hidden;font-family:'Bricolage';color:#17140f;
     font-optical-sizing:auto;-webkit-font-smoothing:antialiased}
.abs{position:absolute}
/* fonds */
.tapis{background:
   linear-gradient(rgba(255,243,220,.16) 2px,transparent 2px) 0 0/120px 120px,
   linear-gradient(90deg,rgba(255,243,220,.16) 2px,transparent 2px) 0 0/120px 120px,
   linear-gradient(rgba(255,243,220,.07) 1px,transparent 1px) 0 0/24px 24px,
   linear-gradient(90deg,rgba(255,243,220,.07) 1px,transparent 1px) 0 0/24px 24px,
   radial-gradient(120% 90% at 0% 0%,rgba(255,201,51,.30),rgba(255,201,51,0) 55%),
   linear-gradient(135deg,#0b6b57 35%,#06483b 100%);color:#fff3dc}
.papier{background:#fff3dc;color:#17140f}
.orange{background:#ff5a1f;color:#17140f}
/* titres : Bricolage 96pt ExtraBold */
.t{font-weight:800;font-variation-settings:'opsz' 96;letter-spacing:-.045em;line-height:.98}
.t .l{display:block;white-space:nowrap}
.hl{display:inline-block;padding:.02em .16em .1em .14em;border-radius:.13em;color:#17140f;transform:rotate(-1.5deg)}
.hl.r{transform:rotate(1.2deg)}
/* carte */
.card{background:#fff3dc;color:#17140f;border:3px solid #17140f;border-radius:26px;box-shadow:9px 9px 0 #06241d}
.card h3{font-weight:800;font-variation-settings:'opsz' 48;letter-spacing:-.025em}
.body{font-weight:400;line-height:1.38}
/* bouton */
.btn{display:inline-block;border:3px solid #17140f;border-radius:999px;box-shadow:7px 7px 0 #06241d;
     font-weight:600;letter-spacing:-.01em;white-space:nowrap}
/* tampon */
.tampon{font-family:'Mono';text-transform:uppercase;letter-spacing:.28em;border:2.5px dashed currentColor;
        border-radius:999px;white-space:nowrap}
.num{display:flex;align-items:center;justify-content:center;border:3px solid #17140f;border-radius:50%;
     font-weight:800;color:#17140f}
.pastille{display:flex;align-items:center;justify-content:center;border:3px solid #17140f;border-radius:18px;font-weight:800}
"""

def page(name, w, h, body, cls='tapis'):
    HTML.mkdir(exist_ok=True)
    doc = f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>{name}</title>
<style>{CSS.replace("@W", str(w)).replace("@H", str(h))}</style></head><body><div class="art {cls}">{body}</div></body></html>"""
    (HTML / f'{name}.html').write_text(doc, encoding='utf8')
    return name

def A(x, y, html, w=None, style=''):
    ws = f'width:{w}px;' if w else ''
    return f'<div class="abs" style="left:{x}px;top:{y}px;{ws}{style}">{html}</div>'

def title(lines, size, color=None):
    """lines : liste de chaînes ; [texte|couleur] = surligneur."""
    out = []
    for i, l in enumerate(lines):
        l = re.sub(r'\[([^|\]]+)\|(\w+)\]', lambda m: f'<span class="hl{" r" if i % 2 else ""}" style="background:{C[m.group(2)]}">{m.group(1)}</span>', l)
        out.append(f'<span class="l">{l}</span>')
    st = f'font-size:{size}px;' + (f'color:{color};' if color else '')
    return f'<div class="t" style="{st}">{"".join(out)}</div>'

def tampon(text, size=20, rot=6, color=None, pad='14px 30px'):
    c = f'color:{color};' if color else ''
    return f'<div class="tampon" style="font-size:{size}px;padding:{pad};transform:rotate({rot}deg);{c}">{text}</div>'

def btn(text, bg='orange', size=36, color='encre', pad='22px 44px'):
    return f'<div class="btn" style="background:{C[bg]};color:{C[color]};font-size:{size}px;padding:{pad}">{text}</div>'

# ================================================================= PROFILS
def profil(name, size=1080):
    s = size
    body = A(0, 0, f'<div style="width:{s}px;height:{s}px;display:flex;align-items:center;justify-content:center">'
                   f'{icon(int(s*.56), style="transform:translate(1.5%,1%)")}</div>')
    return page(name, s, s, body)

# ================================================================= BANNIÈRES
def banniere_facebook(name):
    w, h = 1640, 624   # 2x 820x312 ; zone sûre mobile : ~1110 px au centre
    body = (A(300, 92, logo(60, 'tapis'))
            + A(300, 196, title(['Des freelances [dispos|orange].', 'Du talent [à la pelle.|jaune]'], 112))
            + A(880, 480, tampon('Montpellier · freelances', 18, -4, 'rgba(255,243,220,.85)')))
    return page(name, w, h, body)

def banniere_linkedin_page(name):
    # page entreprise : 1128x191, rendu x2 = 2256x382 ; le logo de page recouvre le bas gauche
    w, h = 2256, 382
    body = (A(760, 70, title(['Des freelances [dispos|orange].'], 110))
            + A(760, 202, title(['Du talent [à la pelle.|jaune]'], 110))
            + A(1880, 270, tampon('Montpellier', 20, -5, 'rgba(255,243,220,.85)')))
    return page(name, w, h, body)

def banniere_linkedin_profil(name):
    # profil personnel (fondateurs, équipe) : 1584x396, 460 px libres à gauche
    w, h = 1584, 396
    body = (A(560, 46, logo(50, 'tapis'))
            + A(560, 128, title(['Des freelances [dispos|orange].', 'Du talent [à la pelle.|jaune]'], 76))
            + A(1220, 310, tampon('Montpellier · freelances', 15, -4, 'rgba(255,243,220,.85)', '10px 22px')))
    return page(name, w, h, body)

# ---------------- couvertures « à la une » Instagram (1080x1920, seul le cercle central compte)
PICTOS = {
 'profils': None,   # la chaise
 'cherche': '<circle cx="44" cy="44" r="26"/><line x1="64" y1="64" x2="86" y2="86"/>',
 'ecris':   '<rect x="14" y="26" width="72" height="50" rx="8"/><polyline points="16,30 50,56 84,30"/>',
 'rejoins': '<line x1="50" y1="18" x2="50" y2="82"/><line x1="18" y1="50" x2="82" y2="50"/>',
 'montpellier': '<path d="M50 88 C50 88 22 60 22 40 a28 28 0 0 1 56 0 C78 60 50 88 50 88Z"/><circle cx="50" cy="40" r="10"/>',
}
def une(name, key):
    w, h = 1080, 1920
    if True:
        picto = (icon(250, 'orange', 'papier') if PICTOS[key] is None else
                 f'<svg viewBox="0 0 100 100" width="230" height="230" fill="none" stroke="#17140f" stroke-width="9" '
                 f'stroke-linecap="round" stroke-linejoin="round">{PICTOS[key]}</svg>')
        inner = (f'<div style="width:440px;height:440px;border-radius:50%;background:#fff3dc;border:5px solid #17140f;'
                 f'box-shadow:12px 12px 0 #06241d;display:flex;align-items:center;justify-content:center">'
                 f'{picto}</div>')
    body = A(0, 0, f'<div style="width:{w}px;height:{h}px;display:flex;align-items:center;justify-content:center">{inner}</div>')
    return page(name, w, h, body)

# ================================================================= POSTS 1080x1350
W, H, M = 1080, 1350, 72

def post01(n):  # Tapis — l'annonce
    b = (A(M, M, logo(58, 'tapis'))
         + A(770, 92, tampon('Nouveau', 19, 6, 'rgba(255,243,220,.85)'))
         + A(M, 250, title(['Du talent', '[à la pelle.|jaune]'], 178))
         + A(M, 690, f'<div class="card" style="padding:40px 44px"><div class="body" style="font-size:34px">'
                     f'<b style="font-weight:800;color:#c2410c">Unemployed.Staff,</b> c’est l’annuaire des freelances '
                     f'de Montpellier. Beaucoup de talents, peu de visibilité&nbsp;: on leur donne une vitrine.</div></div>', 936)
         + A(M, 1010, btn('Voir les profils : lien en bio'))
         + A(780, 1180, tampon('Montpellier', 19, -6, 'rgba(255,243,220,.85)')))
    return page(n, W, H, b)

def post02(n):  # Papier — le concept de la chaise
    b = (A(M, M, logo(58, 'papier'))
         + A(M, 230, title(['Pas de poste fixe.', '[Toujours une chaise.|orange]'], 104))
         + A(610, 540, icon(470, 'orange', 'papier', 'transform:rotate(4deg)'))
         + A(M, 560, f'<div class="card" style="padding:38px 40px">'
                     f'<h3 style="font-size:40px;margin-bottom:16px">Une place à table</h3>'
                     f'<div class="body" style="font-size:31px">Une chaise pliante se déplie partout. '
                     f'Ici, chaque talent a la sienne.</div></div>', 500)
         + A(M, 1190, tampon('Le logo · chaise dépliée', 18, -3, C['encre'])))
    return page(n, W, H, b, 'papier')

def post03(n):  # Tapis — comment ça marche
    steps = [('1', 'orange', 'Cherche', 'Tape un métier, un outil ou une ville.'),
             ('2', 'jaune', 'Repère', 'Une carte par freelance. Pastille verte&nbsp;: dispo.'),
             ('3', 'menthe', 'Écris', 'Le bouton «&nbsp;Contacter&nbsp;» ouvre un mail déjà rédigé.')]
    cards = ''
    for i, (k, col, t, d) in enumerate(steps):
        y = 590 + i * 218
        cards += A(M, y, f'<div class="card" style="height:180px;display:flex;align-items:center;gap:34px;padding:0 40px">'
                         f'<div class="num" style="width:84px;height:84px;flex:none;font-size:42px;background:{C[col]}">{k}</div>'
                         f'<div><h3 style="font-size:46px">{t}</h3><div class="body" style="font-size:29px;margin-top:6px">{d}</div></div></div>', 936)
    b = (A(M, M, logo(58, 'tapis'))
         + A(M, 236, title(['Comment', 'ça [marche ?|jaune]'], 150)) + cards)
    return page(n, W, H, b)

def post04(n):  # Papier — les métiers
    cells = ''
    for i, (ini, lab, col) in enumerate(METIERS + [('+', 'Et bientôt le tien&nbsp;?', None)]):
        x = M + (i % 2) * 480; y = 560 + (i // 2) * 168
        if col:
            cells += A(x, y, f'<div class="card" style="height:136px;display:flex;align-items:center;gap:24px;padding:0 26px;box-shadow:7px 7px 0 #06241d">'
                             f'<div class="pastille" style="width:80px;height:80px;flex:none;font-size:32px;background:{col}">{ini}</div>'
                             f'<div style="font-weight:600;font-size:29px;line-height:1.1">{lab}</div></div>', 456)
        else:
            cells += A(x, y, f'<div style="height:136px;display:flex;align-items:center;gap:24px;padding:0 26px;border:3px dashed #17140f;border-radius:26px">'
                             f'<div class="pastille" style="width:80px;height:80px;flex:none;font-size:44px;background:#ffc933">+</div>'
                             f'<div style="font-weight:600;font-size:29px;line-height:1.1">{lab}</div></div>', 456)
    b = (A(M, M, logo(58, 'papier'))
         + A(M, 236, title(['Sept métiers,', '[une adresse.|orange]'], 132)) + cells)
    return page(n, W, H, b, 'papier')

def post05(n):  # Orange — côté clients
    b = (A(M, M, logo(58, 'orange'))
         + A(700, 96, tampon('Sans intermédiaire', 18, 6, C['encre']))
         + A(M, 250, title(['Un projet&nbsp;?', '[Écris-lui.|papier]'], 196))
         + A(M, 720, f'<div class="card" style="padding:40px 44px">'
                     f'<h3 style="font-size:46px;margin-bottom:14px">Cherche, repère, écris.</h3>'
                     f'<div class="body" style="font-size:33px">Le mail est déjà rédigé.<br>Il ne reste qu’à l’envoyer.</div></div>', 760)
         + A(M, 1130, btn('Trouver un freelance : lien en bio', 'papier')))
    return page(n, W, H, b, 'orange')

def post06(n):  # Papier — côté freelances
    pts = [('Ton profil', 'métier, ville, compétences.'), ('Ta pastille verte', 'quand tu es dispo.'),
           ('Les clients', 't’écrivent en direct.')]
    rows = ''.join(f'<div style="display:flex;align-items:center;gap:24px;{"margin-top:26px" if i else ""}">'
                   f'<div class="num" style="width:62px;height:62px;flex:none;font-size:30px;background:{C[c]}">{i+1}</div>'
                   f'<div class="body" style="font-size:32px"><b style="font-weight:800">{a}</b> {d}</div></div>'
                   for i, ((a, d), c) in enumerate(zip(pts, ['orange', 'jaune', 'menthe'])))
    b = (A(M, M, logo(58, 'papier'))
         + A(M, 236, title(['Tu es freelance&nbsp;?', '[Prends ta chaise.|orange]'], 112))
         + A(M, 600, f'<div class="card" style="padding:44px 44px">{rows}</div>', 936)
         + A(M, 1010, btn('Rejoins l’annuaire : lien en bio', 'jaune'))
         + A(560, 1190, tampon('Freelances · Montpellier', 17, -5, C['encre'])))
    return page(n, W, H, b, 'papier')

def post07(n):  # Tapis — les valeurs
    vals = [('direct', 'orange', 'On te répond vite.'), ('chaleureux', 'jaune', 'Par la communauté, pour elle.'),
            ('malin', 'menthe', 'Un clic de trop, c’est un client perdu.'), ('franc', 'rose', 'On se parle sans intermédiaire.'),
            ('local', 'bleu', 'Né à Montpellier.')]
    rows = ''
    for i, (v, c, d) in enumerate(vals):
        y = 530 + i * 148
        rot = [-2, 1.5, -1, 2, -1.5][i]
        rows += A(M, y, f'<div class="t" style="font-size:92px;display:inline-block;background:{C[c]};color:#17140f;'
                        f'padding:2px 22px 12px;border-radius:14px;transform:rotate({rot}deg)">{v}</div>')
        rows += A(560, y + 34, f'<div class="body" style="font-size:30px;color:#fff3dc">{d}</div>', 450)
    b = (A(M, M, logo(58, 'tapis'))
         + A(M, 236, title(['Notre caractère', '[en cinq mots.|jaune]'], 112)) + rows)
    return page(n, W, H, b)

def post08(n):  # Papier — profil à la une (appel à candidatures)
    card = (f'<div class="card" style="padding:40px;transform:rotate(-2deg)">'
            f'<div style="display:flex;gap:36px;align-items:center">'
            f'<div class="pastille" style="width:170px;height:170px;flex:none;font-size:66px;background:#ffb4a2;border-radius:26px">TOI</div>'
            f'<div><div style="font-weight:800;font-variation-settings:\'opsz\' 48;font-size:50px;letter-spacing:-.02em">Ton nom ici</div>'
            f'<div style="font-weight:600;font-size:31px;margin-top:6px">Ton métier</div>'
            f'<div style="font-size:28px;color:#6a5f4a;margin-top:8px;display:flex;align-items:center;gap:12px">Montpellier '
            f'<span style="width:20px;height:20px;border-radius:50%;background:#1f9d55;display:inline-block;margin-left:10px"></span> Disponible</div></div></div>'
            f'<div style="display:flex;gap:14px;margin-top:30px">'
            + ''.join(f'<div style="border:2.5px solid #17140f;border-radius:999px;padding:8px 22px;font-size:25px;background:#f0e0bd">{t}</div>'
                      for t in ['Ton outil', 'Ta spécialité', 'Ton style'])
            + '</div></div>')
    b = (A(M, M, logo(58, 'papier'))
         + A(720, 92, tampon('Profil à la une', 18, 6, C['encre']))
         + A(M, 236, title(['Ce mois-ci,', '[ce sera toi ?|jaune]'], 136))
         + A(M + 10, 640, card, 900)
         + A(M, 1100, btn('Inscris-toi : lien en bio')))
    return page(n, W, H, b, 'papier')

def post09(n):  # Tapis — ancrage Montpellier
    quartiers = ['Écusson', 'Antigone', 'Beaux-Arts', 'Port Marianne', 'Boutonnet']
    tags = ''.join(f'<div style="display:inline-block;margin:0 14px 16px 0;border:2.5px solid #fff3dc;border-radius:999px;'
                   f'padding:10px 26px;font-size:27px;font-weight:600;color:#fff3dc">{q}</div>' for q in quartiers)
    b = (A(M, M, logo(58, 'tapis'))
         + A(M, 236, title(['Né entre potes,', '[à Montpellier.|jaune]'], 118))
         + A(M, 590, f'<div class="card" style="padding:40px 44px"><div class="body" style="font-size:33px">'
                     f'Un réseau où l’on peut boire un café. Les freelances d’ici, pour les projets d’ici.</div></div>', 936)
         + A(M, 860, tags, 936)
         + A(M, 1130, btn('Voir les profils : lien en bio'))
         + A(760, 1150, tampon('Montpellier', 19, -6, 'rgba(255,243,220,.85)')))
    return page(n, W, H, b)

POSTS = [post01, post02, post03, post04, post05, post06, post07, post08, post09]

# ================================================================= POSTS 10 à 15 (Instagram, 2e vague)
def steps_cards(items, y0, step=200, hcard=176):
    out = ''
    for i, (k, col, t, d) in enumerate(items):
        out += A(M, y0 + i * step, f'<div class="card" style="height:{hcard}px;display:flex;align-items:center;gap:34px;padding:0 40px">'
                 f'<div class="num" style="width:84px;height:84px;flex:none;font-size:42px;background:{C[col]}">{k}</div>'
                 f'<div><h3 style="font-size:44px">{t}</h3><div class="body" style="font-size:29px;margin-top:6px">{d}</div></div></div>', 936)
    return out

def post10(n):  # Papier — côté clients : le brief
    b = (A(M, M, logo(58, 'papier'))
         + A(730, 96, tampon('Côté clients', 18, 6, C['encre']))
         + A(M, 236, title(['Un bon brief', '[en 3 lignes.|orange]'], 140))
         + steps_cards([('1', 'orange', 'Le métier', 'Graphiste, photographe, monteur&nbsp;: qui tu cherches.'),
                        ('2', 'jaune', 'Le délai', 'Pour quand, et à quel rythme.'),
                        ('3', 'menthe', 'Le budget', 'Une fourchette suffit pour démarrer.')], 590)
         + A(M, 1220, '<div class="body" style="font-size:27px;color:#6a5f4a">Le reste, vous le réglez ensemble, en direct.</div>', 936))
    return page(n, W, H, b, 'papier')

def post11(n):  # Tapis — pourquoi ce nom
    rows = [('Unemployed', C['papier'], 'Pas de poste fixe, pas de chaise attitrée.'),
            ('Staff', C['papier'], 'Toujours de l’équipe, sur un tournage comme à un festival.'),
            ('<span style="display:inline-block;width:44px;height:44px;border-radius:50%;background:#ff5a1f"></span>', None, 'Le point, c’est toi&nbsp;: le freelance qui s’installe.')]
    inner = ''
    for i, (w, _, d) in enumerate(rows):
        sep = 'border-top:2px solid #f0e0bd;' if i else ''
        inner += (f'<div style="display:flex;align-items:center;gap:30px;padding:30px 0;{sep}">'
                  f'<div class="t" style="font-size:{90 if i == 2 else 52}px;width:300px;flex:none;line-height:.9">{w}</div>'
                  f'<div class="body" style="font-size:30px">{d}</div></div>')
    b = (A(M, M, logo(58, 'tapis'))
         + A(780, 92, tampon('Notre nom', 19, 6, 'rgba(255,243,220,.85)'))
         + A(M, 236, title(['Pourquoi', '[ce nom ?|jaune]'], 170))
         + A(M, 690, f'<div class="card" style="padding:14px 44px">{inner}</div>', 936))
    return page(n, W, H, b)

def post12(n):  # Papier — on parle comme toi
    rows = [('Écris-lui en un clic.', 'Veuillez prendre contact avec le prestataire.'),
            ('Disponible pour une mission', 'En recherche active d’opportunités'),
            ('Né entre potes', 'Écosystème collaboratif innovant')]
    cell = 'padding:26px 30px;font-size:29px;line-height:1.25;'
    tbl = ('<div class="card" style="overflow:hidden;display:grid;grid-template-columns:1fr 1fr">'
           f'<div style="{cell}background:#7cf0c3;font-weight:800;font-size:36px;border-bottom:3px solid #17140f;border-right:3px solid #17140f">✓ On dit</div>'
           f'<div style="{cell}background:#ff5a1f;font-weight:800;font-size:36px;border-bottom:3px solid #17140f">✕ On évite</div>')
    for i, (a, e) in enumerate(rows):
        bt = 'border-top:2px solid #f0e0bd;' if i else ''
        tbl += (f'<div style="{cell}{bt}font-weight:600;border-right:3px solid #17140f">{a}</div>'
                f'<div style="{cell}{bt}color:#6a5f4a">{e}</div>')
    tbl += '</div>'
    b = (A(M, M, logo(58, 'papier'))
         + A(760, 96, tampon('Ton et voix', 18, 6, C['encre']))
         + A(M, 236, title(['On parle', '[comme toi.|jaune]'], 160))
         + A(M, 640, tbl, 936)
         + A(M, 1200, '<div class="body" style="font-size:28px;color:#6a5f4a">Phrases courtes, verbes d’action, zéro jargon.</div>', 936))
    return page(n, W, H, b, 'papier')

def post13(n):  # Tapis — Behance
    thumbs = ''.join(f'<div style="flex:1;height:200px;border:3px solid #17140f;border-radius:18px;background:{c};'
                     f'display:flex;align-items:flex-end;padding:14px 16px;font-family:Mono;font-size:18px;letter-spacing:.12em">PROJET {i+1}</div>'
                     for i, c in enumerate([C['peche'], C['lilas'], C['menthe']]))
    card = (f'<div class="card" style="padding:36px 40px">'
            f'<div style="display:flex;gap:28px;align-items:center">'
            f'<div class="pastille" style="width:110px;height:110px;flex:none;font-size:40px;background:#a0c4ff;border-radius:22px">TOI</div>'
            f'<div><div style="font-weight:800;font-variation-settings:\'opsz\' 48;font-size:42px;letter-spacing:-.02em">Ton nom</div>'
            f'<div style="font-weight:600;font-size:28px;margin-top:4px">Cadreur-monteur · Montpellier</div></div></div>'
            f'<div style="display:flex;gap:18px;margin-top:30px">{thumbs}</div>'
            f'<div class="body" style="font-size:24px;color:#6a5f4a;margin-top:18px">Importés depuis Behance, mis à jour tout seuls.</div></div>')
    b = (A(M, M, logo(58, 'tapis'))
         + A(M, 236, title(['Ton Behance,', '[rangé tout seul.|orange]'], 124))
         + A(M, 590, card, 936)
         + A(M, 1130, btn('Rejoins l’annuaire : lien en bio', 'jaune')))
    return page(n, W, H, b)

def post14(n):  # Orange — un métier, pas une pause
    b = (A(M, M, logo(58, 'orange'))
         + A(790, 96, tampon('Freelance', 18, 6, C['encre']))
         + A(M, 250, title(['Un métier,', '[pas une pause.|papier]'], 150))
         + A(M, 640, f'<div class="card" style="padding:40px 44px"><div class="body" style="font-size:34px">'
                     f'Freelance, ce n’est pas «&nbsp;en attendant&nbsp;», ni «&nbsp;entre deux postes&nbsp;». '
                     f'C’est un choix, et un savoir-faire.</div></div>', 936)
         + A(M, 960, btn('Voir les profils : lien en bio', 'papier'))
         + A(700, 920, icon(330, 'encre', 'papier', 'transform:rotate(6deg)')))
    return page(n, W, H, b, 'orange')

def post15(n):  # Tapis — sondage local
    opts = [('A', 'orange', 'Au café'), ('B', 'jaune', 'En coworking'), ('C', 'menthe', 'À la médiathèque'), ('D', 'rose', 'Chez toi')]
    cells = ''
    for i, (k, c, t) in enumerate(opts):
        x = M + (i % 2) * 480; y = 650 + (i // 2) * 186
        cells += A(x, y, f'<div class="card" style="height:150px;display:flex;align-items:center;gap:24px;padding:0 28px">'
                         f'<div class="num" style="width:78px;height:78px;flex:none;font-size:38px;background:{C[c]}">{k}</div>'
                         f'<div style="font-weight:800;font-variation-settings:\'opsz\' 48;font-size:36px;letter-spacing:-.02em">{t}</div></div>', 456)
    b = (A(M, M, logo(58, 'tapis'))
         + A(760, 92, tampon('Montpellier', 19, 6, 'rgba(255,243,220,.85)'))
         + A(M, 236, title(['Tu bosses', '[où, toi ?|jaune]'], 170))
         + cells
         + A(M, 1050, '<div class="body" style="font-size:31px;color:#fff3dc">Donne ta lettre et ton spot préféré.</div>', 936)
         + A(M, 1140, btn('Réponds en commentaire')))
    return page(n, W, H, b)

POSTS_IG2 = [post10, post11, post12, post13, post14, post15]

# ================================================================= export
JOBS = []   # (nom html, sous-dossier, fichier, w, h)
def job(name, folder, fname, w, h):
    JOBS.append((name, folder, fname, w, h))

def build():
    for i, f in enumerate(POSTS, 1):
        n = f(f'post-{i:02d}')
        for net in ('instagram', 'facebook', 'linkedin'):
            job(n, f'{net}/posts', f'{net}_post-{i:02d}_1080x1350.png', W, H)
    for i, f in enumerate(POSTS_IG2, 10):
        n = f(f'post-{i:02d}')
        job(n, 'instagram/posts', f'instagram_post-{i:02d}_1080x1350.png', W, H)
    # Photo de profil : export direct du plan de travail « 68 - photo de profil RS » de la charte
    # (sources/photo-de-profil_charte-PT68.png), copié tel quel sur les trois réseaux.
    for net in ('instagram', 'facebook', 'linkedin'):
        (OUT / net).mkdir(parents=True, exist_ok=True)
        (OUT / net / f'{net}_photo-de-profil_1080x1080.png').write_bytes((ROOT / 'photo-de-profil_charte-PT68.png').read_bytes())
    banniere_facebook('banniere-facebook'); job('banniere-facebook', 'facebook', 'facebook_couverture_1640x624.png', 1640, 624)
    banniere_linkedin_page('banniere-linkedin-page'); job('banniere-linkedin-page', 'linkedin', 'linkedin_page-entreprise_banniere_1128x191@2x.png', 2256, 382)
    banniere_linkedin_profil('banniere-linkedin-profil'); job('banniere-linkedin-profil', 'linkedin', 'linkedin_profil-perso_banniere_1584x396.png', 1584, 396)
    for k, lab in [('profils', '1-profils'), ('cherche', '2-comment-ca-marche'), ('ecris', '3-contact'),
                   ('rejoins', '4-rejoindre'), ('montpellier', '5-montpellier')]:
        une(f'une-{k}', k); job(f'une-{k}', 'instagram/stories-a-la-une', f'instagram_a-la-une_{lab}_1080x1920.png', 1080, 1920)

def noir(png):
    from PIL import Image
    im = Image.open(png).convert('RGB').resize((54, 68))
    px = list(im.get_flattened_data()) if hasattr(im, 'get_flattened_data') else list(im.getdata())
    return sum(1 for p in px if max(p) < 8) > 6

def shoot(only=None):
    done = set()
    for name, folder, fname, w, h in JOBS:
        if only and name not in only: continue
        d = OUT / folder; d.mkdir(parents=True, exist_ok=True)
        tmp = HTML / f'{name}.png'
        for essai in range(4):
          if name in done: break
          subprocess.run([EDGE, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
                            '--run-all-compositor-stages-before-draw', '--virtual-time-budget=6000',
                            f'--window-size={w},{h}', f'--screenshot={tmp}', (HTML / f'{name}.html').as_uri()],
                           capture_output=True, timeout=120)
          if not noir(tmp): done.add(name)
          else: print('  zone noire, nouvel essai', name)
        (d / fname).write_bytes(tmp.read_bytes())
        print('ok', folder, fname)

if __name__ == '__main__':
    build()
    shoot(set(sys.argv[1:]) or None)
