"""
Cartoon pictures for the AI Career Profiler, drawn as SVG (no image files needed).

career_picture(career_id)     -> square cartoon of a person dressed for that career
question_picture(question_id) -> small cartoon scene for each quiz question

To use your own images instead, put PNG files in
  frontend/images/careers/<career_id>.png
  frontend/images/questions/<question_id>.png
and they will be shown instead of the drawings.
"""

import base64
from pathlib import Path

INK = "#2D3142"          # outline colour
WHITE = "#FFFFFF"
GOLD = "#F2C14E"
SKIN = {"light": "#F7D7BE", "tan": "#E9B48A", "brown": "#C68A5E", "dark": "#8A5A3C", "zombie": "#9ED69A"}
HAIR = {"black": "#2A2A2A", "brown": "#5A3A24", "grey": "#A7ADB5", "red": "#8E3B2E"}
IMAGES = Path(__file__).parent / "images"


def svg(width, height, body):
    style = (f"<style>.o{{stroke:{INK};stroke-width:3;stroke-linejoin:round;stroke-linecap:round}}"
             f".t{{font-family:Arial,Helvetica,sans-serif;font-weight:700}}</style>")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">'
            f"{style}{body}</svg>")


def to_img_tag(svg_text, css=""):
    data = base64.b64encode(svg_text.encode("utf-8")).decode("ascii")
    return f'<img src="data:image/svg+xml;base64,{data}" style="{css}"/>'


def png_img_tag(path, css=""):
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return f'<img src="data:image/png;base64,{data}" style="{css}"/>'


# =====================================================
# THE CARTOON PERSON (drawn in a 240 x 240 box)
# =====================================================

def person(skin="tan", hair="black", hair_style="short", outfit="#5B8DEF", collar="tshirt",
           head=None, glasses=False, mouth="smile", eyes="normal", shirt=WHITE):
    s = SKIN[skin]
    h = HAIR[hair]
    parts = []

    # Hair that falls behind the head and shoulders
    if hair_style == "long":
        parts.append(f'<path class="o" fill="{h}" d="M74,98 C66,46 100,38 120,38 C146,38 176,50 166,100 '
                     f'L172,166 C150,174 90,174 68,166 Z"/>')
    if hair_style == "bun":
        parts.append(f'<circle class="o" cx="120" cy="40" r="16" fill="{h}"/>')

    # Neck and body
    parts.append(f'<rect class="o" x="107" y="116" width="26" height="40" rx="9" fill="{s}"/>')
    parts.append(f'<path class="o" fill="{outfit}" d="M44,242 C44,178 76,150 120,150 C164,150 196,178 196,242 Z"/>')
    parts.append(collar_shapes(collar, outfit, s, shirt))

    # Ears and head
    parts.append(f'<circle class="o" cx="79" cy="98" r="9" fill="{s}"/>')
    parts.append(f'<circle class="o" cx="161" cy="98" r="9" fill="{s}"/>')
    parts.append(f'<circle class="o" cx="120" cy="92" r="42" fill="{s}"/>')

    # Hair on top of the head
    if hair_style in ["short", "long", "bun"]:
        parts.append(f'<path class="o" fill="{h}" d="M78,94 C72,52 100,42 122,44 C150,46 170,62 162,96 '
                     f'C158,80 148,70 134,66 C122,76 100,80 84,80 C81,84 79,89 78,94 Z"/>')
    elif hair_style == "curly":
        for x, y in [(88, 66), (104, 54), (122, 50), (140, 54), (154, 68), (82, 82), (160, 84)]:
            parts.append(f'<circle class="o" cx="{x}" cy="{y}" r="13" fill="{h}"/>')
    elif hair_style == "spiky":
        parts.append(f'<path class="o" fill="{h}" d="M78,90 L80,62 L92,70 L96,48 L110,62 L118,40 L128,60 '
                     f'L142,46 L146,66 L160,58 L162,90 C150,72 92,72 78,90 Z"/>')
    elif hair_style == "grey_side":
        parts.append(f'<path class="o" fill="{h}" d="M78,96 C76,78 82,70 90,68 L92,88 Z"/>')
        parts.append(f'<path class="o" fill="{h}" d="M162,96 C164,78 158,70 150,68 L148,88 Z"/>')

    # Face
    if eyes == "x":
        parts.append(f'<path class="o" fill="none" d="M99,91 L109,101 M109,91 L99,101 M131,91 L141,101 M141,91 L131,101"/>')
    elif eyes == "shades":
        parts.append(f'<rect class="o" x="92" y="88" width="26" height="15" rx="6" fill="{INK}"/>')
        parts.append(f'<rect class="o" x="122" y="88" width="26" height="15" rx="6" fill="{INK}"/>')
        parts.append(f'<path class="o" fill="none" d="M118,93 L122,93"/>')
    else:
        parts.append(f'<ellipse cx="104" cy="96" rx="4.8" ry="6" fill="{INK}"/>')
        parts.append(f'<ellipse cx="136" cy="96" rx="4.8" ry="6" fill="{INK}"/>')
        parts.append(f'<circle cx="105.8" cy="93.6" r="1.8" fill="{WHITE}"/>')
        parts.append(f'<circle cx="137.8" cy="93.6" r="1.8" fill="{WHITE}"/>')
    parts.append('<ellipse cx="94" cy="110" rx="7" ry="4" fill="#F28B82" opacity="0.45"/>')
    parts.append('<ellipse cx="146" cy="110" rx="7" ry="4" fill="#F28B82" opacity="0.45"/>')
    if mouth == "open":
        parts.append(f'<path class="o" fill="#B84A4A" d="M106,111 Q120,130 134,111 Z"/>')
    elif mouth == "worried":
        parts.append(f'<path class="o" fill="none" d="M110,118 Q120,111 130,118"/>')
    elif mouth == "zombie":
        parts.append(f'<path class="o" fill="none" d="M106,116 L112,112 L118,117 L124,112 L130,117 L135,113"/>')
    else:
        parts.append(f'<path class="o" fill="none" d="M108,111 Q120,123 132,111"/>')

    if glasses:
        parts.append(f'<circle class="o" cx="104" cy="96" r="11" fill="none"/>')
        parts.append(f'<circle class="o" cx="136" cy="96" r="11" fill="none"/>')
        parts.append(f'<path class="o" fill="none" d="M115,96 L125,96"/>')

    if head:
        parts.append(HEADWEAR[head])
    return "".join(parts)


def collar_shapes(collar, outfit, skin, shirt):
    if collar == "shirt":
        return (f'<path class="o" fill="{WHITE}" d="M104,150 L120,170 L111,178 L97,157 Z"/>'
                f'<path class="o" fill="{WHITE}" d="M136,150 L120,170 L129,178 L143,157 Z"/>'
                f'<path class="o" fill="none" d="M120,172 L120,240"/>')
    if collar == "uniform":
        return (f'<path class="o" fill="{outfit}" d="M104,150 L120,170 L110,180 L96,157 Z"/>'
                f'<path class="o" fill="{outfit}" d="M136,150 L120,170 L130,180 L144,157 Z"/>'
                f'<path class="o" fill="none" d="M120,172 L120,240"/>'
                f'<rect class="o" x="54" y="168" width="34" height="10" rx="3" fill="#14284B" transform="rotate(-24 71 173)"/>'
                f'<rect class="o" x="152" y="168" width="34" height="10" rx="3" fill="#14284B" transform="rotate(24 169 173)"/>'
                f'<rect class="o" x="76" y="194" width="30" height="24" rx="4" fill="{outfit}"/>'
                f'<rect class="o" x="134" y="194" width="30" height="24" rx="4" fill="{outfit}"/>')
    if collar == "coat":
        return (f'<path class="o" fill="{shirt}" d="M103,151 L120,198 L137,151 Z"/>'
                f'<path class="o" fill="none" d="M103,151 L116,206 M137,151 L124,206"/>'
                f'<rect class="o" x="146" y="200" width="22" height="18" rx="3" fill="{WHITE}"/>'
                f'<path class="o" fill="none" d="M151,200 L151,192 M158,200 L158,194"/>')
    if collar == "suit":
        return (f'<path class="o" fill="{WHITE}" d="M104,151 L120,190 L136,151 Z"/>'
                f'<path class="o" fill="{shirt}" d="M116,160 L124,160 L127,192 L120,202 L113,192 Z"/>'
                f'<path class="o" fill="none" d="M104,151 L118,212 M136,151 L122,212"/>')
    if collar == "hoodie":
        return (f'<path class="o" fill="none" stroke-width="7" d="M92,154 Q120,182 148,154" style="stroke:{shade(outfit)}"/>'
                f'<path class="o" fill="none" d="M112,170 L110,196 M128,170 L130,196"/>'
                f'<rect class="o" x="92" y="206" width="56" height="24" rx="8" fill="{shade(outfit)}"/>')
    if collar == "scrubs":
        return (f'<path class="o" fill="{skin}" d="M106,151 L120,174 L134,151 Z"/>'
                f'<rect class="o" x="138" y="190" width="24" height="20" rx="3" fill="{outfit}"/>')
    if collar == "chef":
        buttons = "".join(f'<circle class="o" cx="{x}" cy="{y}" r="3.5" fill="{WHITE}"/>'
                          for x in [110, 132] for y in [180, 200, 220])
        return (f'<path class="o" fill="{WHITE}" d="M100,150 L140,150 L142,162 L98,162 Z"/>'
                f'<path class="o" fill="none" d="M98,162 L150,240"/>{buttons}')
    if collar == "vest":
        return (f'<path class="o" fill="#FF8C42" d="M64,190 C70,164 92,152 106,151 L112,240 L58,240 Z"/>'
                f'<path class="o" fill="#FF8C42" d="M176,190 C170,164 148,152 134,151 L128,240 L182,240 Z"/>'
                f'<rect x="60" y="206" width="50" height="7" fill="#F9F871"/>'
                f'<rect x="130" y="206" width="50" height="7" fill="#F9F871"/>')
    if collar == "sport":
        return (f'<path class="o" fill="none" d="M104,151 Q120,166 136,151"/>'
                f'<path class="o" fill="none" d="M60,200 L180,200" style="stroke:{WHITE}" stroke-width="7"/>')
    # plain t-shirt
    return f'<path class="o" fill="none" d="M104,151 Q120,166 136,151"/>'


def shade(colour):
    """A darker version of a hex colour."""
    r, g, b = int(colour[1:3], 16), int(colour[3:5], 16), int(colour[5:7], 16)
    return f"#{int(r * .75):02x}{int(g * .75):02x}{int(b * .75):02x}"


HEADWEAR = {
    "police": (
        f'<path class="o" fill="#1F3A68" d="M68,68 C66,36 174,36 172,68 Q120,78 68,68 Z"/>'
        f'<rect class="o" x="80" y="62" width="80" height="14" rx="3" fill="#14284B"/>'
        f'<path class="o" fill="#111827" d="M74,74 Q120,92 166,74 L168,81 Q120,104 72,81 Z"/>'
        f'<circle class="o" cx="120" cy="56" r="8" fill="{GOLD}"/>'
        f'<circle cx="120" cy="56" r="3" fill="#C8962E"/>'),
    "pilot": (
        f'<path class="o" fill="#1B2A41" d="M68,68 C66,36 174,36 172,68 Q120,78 68,68 Z"/>'
        f'<rect class="o" x="80" y="62" width="80" height="14" rx="3" fill="#0F1A2A"/>'
        f'<path class="o" fill="#111827" d="M74,74 Q120,92 166,74 L168,81 Q120,104 72,81 Z"/>'
        f'<path fill="{GOLD}" d="M84,80 Q120,95 156,80 L156,84 Q120,99 84,84 Z"/>'
        f'<path class="o" fill="{GOLD}" d="M120,50 L100,46 L106,54 L96,54 L120,60 L144,54 L134,54 L140,46 Z"/>'
        f'<circle class="o" cx="120" cy="54" r="5" fill="{GOLD}"/>'),
    "chef": (
        f'<circle class="o" cx="96" cy="40" r="18" fill="{WHITE}"/>'
        f'<circle class="o" cx="144" cy="40" r="18" fill="{WHITE}"/>'
        f'<circle class="o" cx="120" cy="28" r="22" fill="{WHITE}"/>'
        f'<rect class="o" x="84" y="40" width="72" height="28" rx="6" fill="{WHITE}"/>'),
    "hard_hat": (
        f'<path class="o" fill="#FFC93C" d="M76,74 C76,32 164,32 164,74 Z"/>'
        f'<rect class="o" x="66" y="70" width="108" height="10" rx="5" fill="#FFC93C"/>'
        f'<path class="o" fill="none" d="M120,38 L120,70"/>'),
    "beret": (
        f'<ellipse class="o" cx="114" cy="56" rx="46" ry="17" fill="#E4572E" transform="rotate(-10 114 56)"/>'
        f'<path class="o" fill="none" d="M112,40 L114,32"/>'),
    "headphones": (
        f'<path fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round" d="M76,94 C74,34 166,34 164,94"/>'
        f'<rect class="o" x="66" y="84" width="18" height="30" rx="7" fill="#7C5CFF"/>'
        f'<rect class="o" x="156" y="84" width="18" height="30" rx="7" fill="#7C5CFF"/>'),
    "goggles": (
        f'<path class="o" fill="none" d="M78,68 L162,68"/>'
        f'<circle class="o" cx="104" cy="66" r="12" fill="#9BE7FF"/>'
        f'<circle class="o" cx="136" cy="66" r="12" fill="#9BE7FF"/>'),
    "cap": (
        f'<path class="o" fill="#E4572E" d="M78,72 C76,36 164,36 162,72 Z"/>'
        f'<path class="o" fill="#E4572E" d="M118,70 L182,72 Q176,82 118,78 Z"/>'
        f'<circle class="o" cx="120" cy="40" r="4" fill="#E4572E"/>'),
    "safari": (
        f'<ellipse class="o" cx="120" cy="66" rx="64" ry="12" fill="#C9A66B"/>'
        f'<path class="o" fill="#D9B97E" d="M84,66 C84,34 156,34 156,66 Z"/>'
        f'<rect x="85" y="56" width="70" height="7" fill="#6B8E4E"/>'),
    "headset": (
        f'<path fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round" d="M78,92 C76,40 164,40 162,92"/>'
        f'<rect class="o" x="70" y="86" width="14" height="22" rx="6" fill="#4ECDC4"/>'
        f'<path class="o" fill="none" d="M78,106 Q86,124 104,120"/>'
        f'<circle class="o" cx="106" cy="120" r="4" fill="{INK}"/>'),
}


# =====================================================
# PROPS (things the person holds or that float beside them)
# =====================================================

PROPS = {
    "laptop": (f'<rect class="o" x="78" y="180" width="84" height="54" rx="6" fill="#CBD5E1"/>'
               f'<circle cx="120" cy="206" r="7" fill="{WHITE}"/>'
               f'<circle class="o" cx="80" cy="214" r="9" fill="SKIN"/><circle class="o" cx="160" cy="214" r="9" fill="SKIN"/>'),
    "code": (f'<rect class="o" x="160" y="22" width="62" height="44" rx="8" fill="#1E293B"/>'
             f'<text x="191" y="51" text-anchor="middle" class="t" font-size="18" fill="#7CFC9A">&lt;/&gt;</text>'),
    "robot": (f'<rect class="o" x="172" y="150" width="44" height="40" rx="10" fill="#B8C4D6"/>'
              f'<circle cx="186" cy="168" r="5" fill="#2EC4B6"/><circle cx="202" cy="168" r="5" fill="#2EC4B6"/>'
              f'<path class="o" fill="none" d="M194,150 L194,140"/><circle class="o" cx="194" cy="137" r="4" fill="#FF6B6B"/>'
              f'<rect class="o" x="180" y="190" width="28" height="22" rx="6" fill="#B8C4D6"/>'),
    "chart": (f'<rect class="o" x="164" y="20" width="62" height="52" rx="8" fill="{WHITE}"/>'
              f'<rect x="174" y="48" width="9" height="16" fill="#5B8DEF"/><rect x="188" y="38" width="9" height="26" fill="#5B8DEF"/>'
              f'<rect x="202" y="30" width="9" height="34" fill="#2EC4B6"/>'),
    "clipboard": (f'<rect class="o" x="150" y="168" width="48" height="62" rx="6" fill="#C8A27A"/>'
                  f'<rect class="o" x="157" y="178" width="34" height="46" rx="3" fill="{WHITE}"/>'
                  f'<rect class="o" x="164" y="162" width="20" height="10" rx="3" fill="#94A3B8"/>'
                  f'<path class="o" fill="none" d="M163,190 L185,190 M163,200 L185,200 M163,210 L178,210"/>'),
    "shield": (f'<path class="o" fill="#2EC4B6" d="M190,18 L222,30 C222,58 210,76 190,86 C170,76 158,58 158,30 Z"/>'
               f'<rect class="o" x="179" y="44" width="22" height="18" rx="3" fill="{WHITE}"/>'
               f'<path class="o" fill="none" d="M183,44 L183,38 Q190,28 197,38 L197,44"/>'),
    "controller": (f'<rect class="o" x="86" y="190" width="68" height="36" rx="18" fill="#7C5CFF"/>'
                   f'<path class="o" fill="none" d="M102,200 L102,214 M95,207 L109,207"/>'
                   f'<circle cx="134" cy="203" r="4" fill="#FF6B6B"/><circle cx="143" cy="211" r="4" fill="#FFC93C"/>'),
    "palette": (f'<path class="o" fill="#F5E6C8" d="M160,170 C186,156 222,170 220,198 C218,214 200,210 194,218 '
                f'C188,230 160,230 154,212 C148,196 146,178 160,170 Z"/>'
                f'<circle cx="170" cy="182" r="5" fill="#E4572E"/><circle cx="186" cy="176" r="5" fill="#2EC4B6"/>'
                f'<circle cx="202" cy="184" r="5" fill="#FFC93C"/><circle cx="174" cy="200" r="5" fill="#7C5CFF"/>'),
    "pen_tablet": (f'<rect class="o" x="150" y="172" width="64" height="48" rx="6" fill="#1E293B"/>'
                   f'<path fill="none" stroke="#FF6B9A" stroke-width="4" stroke-linecap="round" d="M160,206 C170,186 182,212 200,184"/>'
                   f'<path class="o" fill="{GOLD}" d="M206,160 L214,166 L196,196 L190,198 L190,192 Z"/>'),
    "compass": (f'<circle class="o" cx="190" cy="44" r="26" fill="{WHITE}"/>'
                f'<path class="o" fill="#E4572E" d="M190,26 L196,44 L190,62 L184,44 Z"/>'),
    "magnifier": (f'<circle class="o" cx="188" cy="186" r="18" fill="#D6F0FF"/>'
                  f'<path fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round" d="M176,200 L160,222"/>'),
    "briefcase": (f'<rect class="o" x="152" y="186" width="56" height="40" rx="6" fill="#8B5E3C"/>'
                  f'<path class="o" fill="none" d="M170,186 L170,178 L190,178 L190,186 M152,202 L208,202"/>'),
    "rocket": (f'<path class="o" fill="{WHITE}" d="M196,20 C214,30 220,56 212,80 L184,80 C176,56 182,30 196,20 Z"/>'
               f'<circle class="o" cx="198" cy="48" r="7" fill="#5B8DEF"/>'
               f'<path class="o" fill="#E4572E" d="M186,80 L198,104 L210,80 Z"/>'),
    "megaphone": (f'<path class="o" fill="#FF6B6B" d="M160,190 L204,170 L204,222 L160,204 Z"/>'
                  f'<rect class="o" x="150" y="188" width="12" height="18" rx="3" fill="{INK}"/>'
                  f'<path class="o" fill="none" d="M212,182 Q220,196 212,210"/>'),
    "handshake": (f'<circle class="o" cx="190" cy="44" r="26" fill="#FFE8A3"/>'
                  f'<text x="190" y="54" text-anchor="middle" font-size="28">🤝</text>'),
    "coins": (f'<path fill="none" stroke="#2EC4B6" stroke-width="6" stroke-linecap="round" d="M162,72 L180,52 L194,62 L216,30"/>'
              f'<path class="o" fill="#2EC4B6" d="M206,26 L222,24 L220,40 Z"/>'
              f'<ellipse class="o" cx="184" cy="212" rx="18" ry="7" fill="{GOLD}"/>'
              f'<ellipse class="o" cx="184" cy="204" rx="18" ry="7" fill="{GOLD}"/>'
              f'<ellipse class="o" cx="184" cy="196" rx="18" ry="7" fill="{GOLD}"/>'),
    "calculator": (f'<rect class="o" x="156" y="166" width="44" height="58" rx="6" fill="#64748B"/>'
                   f'<rect class="o" x="163" y="173" width="30" height="12" rx="2" fill="#C7F9CC"/>'
                   + "".join(f'<rect x="{x}" y="{y}" width="8" height="7" rx="2" fill="{WHITE}"/>'
                             for x in [164, 174, 184] for y in [192, 203, 213])),
    "heart_bubble": (f'<path class="o" fill="{WHITE}" d="M162,22 L222,22 Q228,22 228,28 L228,62 Q228,68 222,68 '
                     f'L184,68 L172,80 L174,68 L162,68 Q156,68 156,62 L156,28 Q156,22 162,22 Z"/>'
                     f'<path fill="#FF6B9A" d="M192,60 C176,48 176,34 186,34 C190,34 192,38 192,40 C192,38 194,34 198,34 '
                     f'C208,34 208,48 192,60 Z"/>'),
    "board": (f'<rect class="o" x="158" y="20" width="68" height="50" rx="4" fill="#2F6B4F"/>'
              f'<text x="192" y="52" text-anchor="middle" class="t" font-size="20" fill="{WHITE}">A+B</text>'),
    "wireframe": (f'<rect class="o" x="158" y="18" width="68" height="56" rx="6" fill="{WHITE}"/>'
                  f'<rect x="164" y="24" width="56" height="10" rx="2" fill="#FF6B9A"/>'
                  f'<rect x="164" y="40" width="24" height="28" rx="2" fill="#CBD5E1"/>'
                  f'<rect x="194" y="40" width="26" height="6" rx="2" fill="#94A3B8"/>'
                  f'<rect x="194" y="51" width="26" height="6" rx="2" fill="#94A3B8"/>'
                  f'<circle cx="207" cy="64" r="4" fill="#5B8DEF"/>'),
    "book": (f'<path class="o" fill="#5B8DEF" d="M150,184 L182,190 L182,230 L150,224 Z"/>'
             f'<path class="o" fill="#FF6B6B" d="M214,184 L182,190 L182,230 L214,224 Z"/>'),
    "stethoscope": (f'<path fill="none" stroke="#64748B" stroke-width="5" stroke-linecap="round" d="M100,152 C92,196 124,204 128,182"/>'
                    f'<path fill="none" stroke="#64748B" stroke-width="5" stroke-linecap="round" d="M140,152 C146,174 136,184 128,182"/>'
                    f'<circle class="o" cx="128" cy="186" r="8" fill="#CBD5E1"/>'),
    "red_cross": (f'<circle class="o" cx="192" cy="42" r="24" fill="{WHITE}"/>'
                  f'<path fill="#E63946" d="M186,26 L198,26 L198,36 L208,36 L208,48 L198,48 L198,58 L186,58 L186,48 '
                  f'L176,48 L176,36 L186,36 Z"/>'),
    "scales": (f'<path class="o" fill="none" d="M190,20 L190,80 M164,34 L216,34 M174,84 L206,84"/>'
               f'<path class="o" fill="{GOLD}" d="M154,56 L174,56 Q164,70 154,56 Z"/>'
               f'<path class="o" fill="none" d="M164,34 L154,56 M164,34 L174,56"/>'
               f'<path class="o" fill="{GOLD}" d="M206,56 L226,56 Q216,70 206,56 Z"/>'
               f'<path class="o" fill="none" d="M216,34 L206,56 M216,34 L226,56"/>'),
    "newspaper": (f'<rect class="o" x="150" y="172" width="62" height="54" rx="4" fill="{WHITE}"/>'
                  f'<rect x="158" y="180" width="46" height="8" fill="{INK}"/>'
                  f'<rect x="158" y="194" width="20" height="22" fill="#94A3B8"/>'
                  f'<path class="o" fill="none" d="M184,198 L204,198 M184,206 L204,206 M184,214 L200,214"/>'),
    "camera": (f'<rect class="o" x="150" y="182" width="64" height="44" rx="8" fill="#334155"/>'
               f'<circle class="o" cx="182" cy="204" r="14" fill="#9BE7FF"/>'
               f'<rect class="o" x="160" y="174" width="18" height="10" rx="3" fill="#334155"/>'
               f'<circle cx="204" cy="190" r="3" fill="#FF6B6B"/>'),
    "blueprint": (f'<rect class="o" x="146" y="170" width="70" height="52" rx="4" fill="#4A90E2"/>'
                  f'<path fill="none" stroke="{WHITE}" stroke-width="2.5" d="M156,212 L156,182 L186,182 L186,198 L206,198 L206,212 Z"/>'),
    "wrench": (f'<path class="o" fill="#94A3B8" d="M166,224 L196,188 C190,176 198,164 210,164 L202,174 L206,182 L214,180 '
               f'L222,172 C224,186 212,196 202,192 L172,230 Z"/>'),
    "gear": (f'<circle class="o" cx="192" cy="44" r="20" fill="#94A3B8"/>'
             f'<circle class="o" cx="192" cy="44" r="8" fill="{WHITE}"/>'
             + "".join(f'<rect class="o" x="187" y="16" width="10" height="10" rx="2" fill="#94A3B8" transform="rotate({a} 192 44)"/>'
                       for a in range(0, 360, 60))),
    "chip": (f'<rect class="o" x="160" y="170" width="52" height="52" rx="6" fill="#334155"/>'
             f'<rect x="174" y="184" width="24" height="24" rx="3" fill="#2EC4B6"/>'
             + "".join(f'<path class="o" fill="none" d="M{x},170 L{x},162 M{x},222 L{x},230"/>' for x in [172, 186, 200])),
    "flask": (f'<path class="o" fill="{WHITE}" d="M178,166 L178,186 L160,222 Q158,230 166,230 L206,230 Q214,230 212,222 '
              f'L194,186 L194,166 Z"/>'
              f'<path fill="#7CFC9A" d="M167,212 L205,212 L210,222 Q211,227 206,227 L166,227 Q161,227 162,222 Z"/>'
              f'<rect class="o" x="174" y="160" width="24" height="8" rx="3" fill="#CBD5E1"/>'
              f'<circle cx="184" cy="146" r="5" fill="#7CFC9A" opacity="0.7"/><circle cx="194" cy="134" r="3.5" fill="#7CFC9A" opacity="0.7"/>'),
    "leaf": (f'<path class="o" fill="#6BCB77" d="M162,226 C150,186 178,164 216,162 C218,200 196,226 162,226 Z"/>'
             f'<path class="o" fill="none" d="M164,224 C178,204 192,188 210,170"/>'),
    "earth": (f'<circle class="o" cx="192" cy="44" r="24" fill="#4A90E2"/>'
              f'<path fill="#6BCB77" d="M176,34 C184,26 196,30 194,40 C192,50 180,46 176,34 Z M196,54 C204,50 212,54 208,62 C202,66 194,62 196,54 Z"/>'),
    "pan": (f'<ellipse class="o" cx="176" cy="200" rx="30" ry="12" fill="#334155"/>'
            f'<rect class="o" x="202" y="196" width="30" height="8" rx="4" fill="#8B5E3C"/>'
            f'<circle cx="168" cy="196" r="6" fill="{GOLD}"/><circle cx="182" cy="198" r="5" fill="#6BCB77"/>'
            f'<path fill="none" stroke="#CBD5E1" stroke-width="3" stroke-linecap="round" d="M166,180 Q160,170 166,160 M180,180 Q174,168 180,156"/>'),
    "bell": (f'<path class="o" fill="{GOLD}" d="M156,214 C156,186 208,186 208,214 Z"/>'
             f'<rect class="o" x="150" y="212" width="64" height="9" rx="3" fill="#C8962E"/>'
             f'<circle class="o" cx="182" cy="182" r="5" fill="{GOLD}"/>'),
    "confetti": "".join(f'<rect x="{x}" y="{y}" width="8" height="8" rx="2" fill="{c}" transform="rotate({r} {x} {y})"/>'
                        for x, y, c, r in [(30, 30, "#FF6B6B", 20), (200, 26, "#FFC93C", 40), (180, 70, "#2EC4B6", 10),
                                           (40, 80, "#7C5CFF", 60), (214, 110, "#FF6B9A", 30), (24, 130, "#FFC93C", 15)]),
    "plane": (f'<path class="o" fill="{WHITE}" d="M160,46 L220,40 Q230,40 228,46 Q226,52 216,52 L160,50 Z"/>'
              f'<path class="o" fill="#5B8DEF" d="M190,48 L176,70 L186,70 L204,50 Z"/>'
              f'<path class="o" fill="#5B8DEF" d="M190,44 L180,28 L188,28 L202,42 Z"/>'),
    "radio": (f'<rect class="o" x="146" y="170" width="18" height="30" rx="4" fill="#111827"/>'
              f'<path class="o" fill="none" d="M150,170 L150,158"/><circle cx="155" cy="180" r="3" fill="#7CFC9A"/>'),
    "badge": f'<path class="o" fill="{GOLD}" d="M88,184 L96,180 L104,184 L104,194 Q96,202 88,194 Z"/>',
    "whistle": (f'<path fill="none" stroke="#E4572E" stroke-width="3" d="M104,152 Q120,196 136,152"/>'
                f'<rect class="o" x="112" y="182" width="18" height="11" rx="5" fill="#CBD5E1"/>'),
    "dumbbell": (f'<rect class="o" x="146" y="196" width="60" height="9" rx="4" fill="#64748B"/>'
                 f'<rect class="o" x="140" y="184" width="14" height="32" rx="4" fill="#334155"/>'
                 f'<rect class="o" x="198" y="184" width="14" height="32" rx="4" fill="#334155"/>'),
    "ship": (f'<path class="o" fill="#E4572E" d="M150,206 L226,206 L216,226 L158,226 Z"/>'
             f'<rect class="o" x="160" y="188" width="18" height="18" fill="#5B8DEF"/>'
             f'<rect class="o" x="178" y="188" width="18" height="18" fill="#FFC93C"/>'
             f'<rect class="o" x="196" y="188" width="18" height="18" fill="#2EC4B6"/>'
             f'<rect class="o" x="169" y="170" width="18" height="18" fill="#6BCB77"/>'),
    "mic": (f'<circle class="o" cx="184" cy="180" r="14" fill="#94A3B8"/>'
            f'<rect class="o" x="179" y="192" width="10" height="34" rx="4" fill="#334155"/>'),
    "play": (f'<rect class="o" x="160" y="22" width="62" height="44" rx="10" fill="#FF3B3B"/>'
             f'<path fill="{WHITE}" d="M184,32 L202,44 L184,56 Z"/>'),
    "people": (f'<circle class="o" cx="178" cy="40" r="10" fill="#FFC93C"/><circle class="o" cx="204" cy="40" r="10" fill="#6BCB77"/>'
               f'<path class="o" fill="#FFC93C" d="M164,74 C164,56 192,56 192,74 Z"/>'
               f'<path class="o" fill="#6BCB77" d="M190,74 C190,56 218,56 218,74 Z"/>'),
    "heart_hands": (f'<path class="o" fill="#FF6B9A" d="M184,224 C150,200 150,172 168,170 C176,170 182,176 184,182 '
                    f'C186,176 192,170 200,170 C218,172 218,200 184,224 Z"/>'),
    "map_pin": (f'<path class="o" fill="#E4572E" d="M192,80 C176,58 168,48 168,38 C168,24 180,16 192,16 C204,16 216,24 216,38 '
                f'C216,48 208,58 192,80 Z"/><circle class="o" cx="192" cy="38" r="8" fill="{WHITE}"/>'),
    "x_ray": (f'<rect class="o" x="158" y="20" width="64" height="54" rx="6" fill="#1E293B"/>'
              f'<path fill="none" stroke="{WHITE}" stroke-width="4" stroke-linecap="round" d="M190,30 L190,66 M178,40 L202,40 '
              f'M176,50 L204,50 M178,60 L202,60"/>'),
    "pilot_stripes": "".join(f'<path fill="none" stroke="{GOLD}" stroke-width="2.5" d="M{x1},{y1} L{x2},{y2}"/>'
                             for x1, y1, x2, y2 in [(60, 176, 66, 188), (66, 172, 72, 184), (72, 168, 78, 180),
                                                    (180, 176, 174, 188), (174, 172, 168, 184), (168, 168, 162, 180)]),
}


def skyline():
    """Faint Singapore skyline (Marina Bay Sands + Supertrees) behind the characters."""
    return ('<g fill="#FFFFFF" opacity="0.55">'
            '<rect x="14" y="150" width="12" height="90"/><rect x="30" y="150" width="12" height="90"/>'
            '<rect x="46" y="150" width="12" height="90"/><path d="M8,146 L66,142 L66,150 L8,152 Z"/>'
            '<path d="M196,160 L204,160 L203,240 L197,240 Z"/><path d="M182,150 Q200,166 218,150 Q200,160 182,150 Z"/>'
            '<ellipse cx="200" cy="152" rx="20" ry="5"/>'
            '<path d="M222,178 L228,178 L227,240 L223,240 Z"/><ellipse cx="225" cy="174" rx="13" ry="4"/></g>')


# =====================================================
# HOW EACH CAREER LOOKS
# =====================================================

CAREER_LOOKS = {
    "software_engineer": dict(bg="#DCEBFF", skin="tan", hair_style="short", outfit="#5B8DEF", collar="hoodie",
                              glasses=True, props=["laptop", "code"]),
    "ai_engineer": dict(bg="#E3DCFF", skin="light", hair_style="bun", outfit="#7C5CFF", collar="hoodie",
                        props=["laptop", "robot"]),
    "data_scientist": dict(bg="#D9F5EF", skin="brown", hair_style="curly", outfit="#2EC4B6", collar="shirt",
                           glasses=True, props=["chart", "magnifier"]),
    "data_analyst": dict(bg="#DCEBFF", skin="light", hair_style="long", outfit="#4A90E2", collar="shirt",
                         props=["chart", "laptop"]),
    "cybersecurity": dict(bg="#D6F5E3", skin="tan", hair_style="short", outfit="#1E293B", collar="hoodie",
                          head="headset", props=["shield", "laptop"]),
    "game_developer": dict(bg="#EDE1FF", skin="tan", hair_style="spiky", outfit="#FF6B6B", collar="tshirt",
                           head="headphones", props=["controller", "code"]),
    "ux_designer": dict(bg="#FFE3EE", skin="light", hair_style="bun", outfit="#FF6B9A", collar="tshirt",
                        glasses=True, props=["pen_tablet", "wireframe"]),
    "graphic_designer": dict(bg="#FFF0D6", skin="brown", hair_style="short", outfit="#2EC4B6", collar="tshirt",
                             head="beret", props=["palette", "confetti"]),
    "product_manager": dict(bg="#E1F0FF", skin="tan", hair_style="long", outfit="#334155", collar="suit",
                            shirt="#5B8DEF", props=["compass", "clipboard"]),
    "business_analyst": dict(bg="#E8EEF5", skin="light", hair_style="short", outfit="#475569", collar="suit",
                             shirt="#E4572E", glasses=True, props=["chart", "clipboard"]),
    "consultant": dict(bg="#E8EEF5", skin="brown", hair_style="short", outfit="#1F2937", collar="suit",
                       shirt="#7C5CFF", props=["briefcase", "chart"]),
    "entrepreneur": dict(bg="#FFE9D6", skin="tan", hair_style="spiky", outfit="#E4572E", collar="hoodie",
                         props=["rocket", "laptop"]),
    "digital_marketer": dict(bg="#FFE3EE", skin="light", hair_style="long", outfit="#FF6B9A", collar="tshirt",
                             props=["megaphone", "play"]),
    "sales": dict(bg="#FFF4D6", skin="brown", hair_style="short", outfit="#1F3A68", collar="suit",
                  shirt="#E4572E", props=["handshake", "briefcase"]),
    "financial_analyst": dict(bg="#DFF7E8", skin="light", hair_style="short", outfit="#1F2937", collar="suit",
                              shirt="#2EC4B6", glasses=True, props=["coins"]),
    "accountant": dict(bg="#E8F3FF", skin="tan", hair_style="bun", outfit="#64748B", collar="shirt",
                       glasses=True, props=["calculator", "chart"]),
    "hr_specialist": dict(bg="#FFF0E6", skin="brown", hair_style="long", outfit="#FF8C42", collar="shirt",
                          props=["people", "clipboard"]),
    "teacher": dict(bg="#E6F7E9", skin="tan", hair_style="bun", outfit="#6BCB77", collar="shirt",
                    glasses=True, props=["board", "book"]),
    "counsellor": dict(bg="#F3E8FF", skin="light", hair_style="long", outfit="#A78BFA", collar="tshirt",
                       props=["heart_bubble"]),
    "doctor": dict(bg="#E3F2FF", skin="tan", hair_style="short", outfit=WHITE, collar="coat", shirt="#7FB3E6",
                   props=["stethoscope", "red_cross"]),
    "nurse": dict(bg="#DFF7F4", skin="brown", hair_style="bun", outfit="#4FB3BF", collar="scrubs",
                  props=["stethoscope", "red_cross"]),
    "physiotherapist": dict(bg="#E6F7E9", skin="light", hair_style="short", outfit="#2EC4B6", collar="sport",
                            props=["x_ray", "dumbbell"]),
    "lawyer": dict(bg="#EFE9E1", skin="brown", hair_style="long", outfit="#1F2937", collar="suit", shirt="#1F2937",
                   props=["scales", "book"]),
    "journalist": dict(bg="#FFF4D6", skin="tan", hair_style="curly", outfit="#C9A66B", collar="shirt",
                       props=["newspaper", "mic"]),
    "content_creator": dict(bg="#FFE3E3", skin="light", hair_style="bun", outfit="#FF6B6B", collar="hoodie",
                            props=["camera", "play"]),
    "architect": dict(bg="#E1F0FF", skin="tan", hair_style="short", outfit="#334155", collar="shirt",
                      glasses=True, props=["blueprint", "compass"]),
    "civil_engineer": dict(bg="#FFF4D6", skin="brown", hair_style="short", outfit="#5B8DEF", collar="vest",
                           head="hard_hat", props=["blueprint"]),
    "mechanical_engineer": dict(bg="#E8EEF5", skin="light", hair_style="short", outfit="#475569", collar="tshirt",
                                head="goggles", props=["wrench", "gear"]),
    "semiconductor_engineer": dict(bg="#DFF7F4", skin="tan", hair_style="bun", outfit="#E0F2FE", collar="scrubs",
                                   head="goggles", props=["chip", "gear"]),
    "research_scientist": dict(bg="#E6F7E9", skin="brown", hair_style="curly", outfit=WHITE, collar="coat",
                               shirt="#6BCB77", head="goggles", props=["flask"]),
    "sustainability": dict(bg="#E3F6DC", skin="tan", hair_style="long", outfit="#6B8E4E", collar="shirt",
                           head="safari", props=["leaf", "earth"]),
    "chef": dict(bg="#FFF0E0", skin="tan", hair_style="short", outfit=WHITE, collar="chef", head="chef",
                 props=["pan"]),
    "hospitality_manager": dict(bg="#F5EBDD", skin="light", hair_style="bun", outfit="#7A2E3B", collar="suit",
                                shirt="#F2C14E", props=["bell", "map_pin"]),
    "event_manager": dict(bg="#FFE9F7", skin="brown", hair_style="long", outfit="#7C5CFF", collar="tshirt",
                          head="headset", props=["confetti", "clipboard"]),
    "pilot": dict(bg="#DCEBFF", skin="tan", hair_style="short", outfit=WHITE, collar="uniform", head="pilot",
                  props=["plane", "pilot_stripes"]),
    "uniformed_officer": dict(bg="#DDE7F7", skin="tan", hair_style="short", outfit="#1F3A68", collar="uniform",
                              head="police", props=["badge", "radio"]),
    "fitness_coach": dict(bg="#FFE9D6", skin="brown", hair_style="short", outfit="#FF8C42", collar="sport",
                          head="cap", props=["whistle", "dumbbell"]),
    "logistics_manager": dict(bg="#E1F0FF", skin="light", hair_style="short", outfit="#2F6B4F", collar="vest",
                              props=["ship", "map_pin"]),
    "social_worker": dict(bg="#FFE8EE", skin="tan", hair_style="long", outfit="#F28482", collar="tshirt",
                          props=["heart_hands", "people"]),
}


# New careers in the database get a cartoon from their category (props, colours, headwear),
# with a face picked from the career id so the characters are not all identical.
CATEGORY_LOOKS = {
    "tech": dict(bg="#DCEBFF", outfit="#5B8DEF", collar="hoodie", props=["laptop", "code"]),
    "design": dict(bg="#FFE3EE", outfit="#FF6B9A", collar="tshirt", props=["pen_tablet", "palette"]),
    "media": dict(bg="#FFF1D6", outfit="#F4A261", collar="shirt", props=["mic", "newspaper"]),
    "business": dict(bg="#E6ECF5", outfit="#334155", collar="suit", props=["briefcase", "chart"]),
    "finance": dict(bg="#E3F5E9", outfit="#2F6B4F", collar="suit", props=["coins", "calculator"]),
    "marketing": dict(bg="#FFE8D9", outfit="#E4572E", collar="shirt", props=["megaphone", "chart"]),
    "health": dict(bg="#E1F5F2", outfit="#2EC4B6", collar="scrubs", props=["stethoscope", "red_cross"]),
    "science": dict(bg="#E8E3FF", outfit=WHITE, collar="coat", props=["flask", "magnifier"]),
    "engineering": dict(bg="#EEF2F7", outfit="#F4A261", collar="tshirt", head="hard_hat", props=["gear", "wrench"]),
    "built": dict(bg="#FFF4D6", outfit="#F4A261", collar="shirt", head="hard_hat", props=["blueprint"]),
    "education": dict(bg="#E6F7E9", outfit="#6BCB77", collar="shirt", props=["book", "board"]),
    "social": dict(bg="#FFEFF3", outfit="#FF8FAB", collar="tshirt", props=["heart_hands", "people"]),
    "law": dict(bg="#ECEAF5", outfit="#1E293B", collar="suit", props=["scales", "book"]),
    "hospitality": dict(bg="#FFF4E0", outfit="#E76F51", collar="shirt", props=["bell", "pan"]),
    "transport": dict(bg="#E1F0FF", outfit="#1D3557", collar="shirt", head="cap", props=["map_pin", "briefcase"]),
    "security": dict(bg="#E3E9F2", outfit="#1D3557", collar="shirt", head="cap", props=["shield", "radio"]),
    "sports": dict(bg="#E3F9E5", outfit="#E4572E", collar="sport", props=["dumbbell", "whistle"]),
    "environment": dict(bg="#E3F5E1", outfit="#6BCB77", collar="shirt", head="safari", props=["leaf", "earth"]),
    "trades": dict(bg="#FFF1D6", outfit="#457B9D", collar="tshirt", head="cap", props=["wrench", "gear"]),
}
FACES = [dict(skin="light", hair_style="bun"), dict(skin="tan", hair_style="short"),
         dict(skin="brown", hair_style="curly"), dict(skin="dark", hair_style="short"),
         dict(skin="light", hair_style="long"), dict(skin="tan", hair_style="long", glasses=True),
         dict(skin="brown", hair_style="short", glasses=True), dict(skin="dark", hair_style="bun")]


def career_look(career_id, category=None):
    if career_id in CAREER_LOOKS:
        return dict(CAREER_LOOKS[career_id])
    if category in CATEGORY_LOOKS:
        face = FACES[sum(ord(char) for char in career_id) % len(FACES)]
        return {**CATEGORY_LOOKS[category], **face}
    return dict(bg="#E1F0FF", outfit="#5B8DEF", props=[])


def career_svg(career_id, category=None):
    look = career_look(career_id, category)
    bg = look.pop("bg")
    props = look.pop("props", [])
    skin = SKIN[look.get("skin", "tan")]
    body = [f'<rect width="240" height="240" rx="36" fill="{bg}"/>', skyline()]
    # Badges, radios and stethoscopes sit on the body, so draw them after the person
    front = [PROPS[name].replace("SKIN", skin) for name in props]
    body.append(person(**look))
    body.extend(front)
    return svg(240, 240, "".join(body))


def career_picture(career_id, size=220, category=None):
    css = f"width:{size}px;height:{size}px;border-radius:28px;display:block;margin:0 auto;"
    custom = IMAGES / "careers" / f"{career_id}.png"
    if custom.exists():
        return png_img_tag(custom, css + "object-fit:cover;")
    return to_img_tag(career_svg(career_id, category), css)


# =====================================================
# QUESTION SCENES (drawn in a 400 x 240 box)
# =====================================================

def place(body, x, y, scale):
    return f'<g transform="translate({x} {y}) scale({scale})">{body}</g>'


def backdrop(colour):
    return f'<rect width="400" height="240" rx="30" fill="{colour}"/>'


def stars(points):
    return "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#FFF7C2"/>' for x, y, r in points)


def scene_saturday():
    rays = "".join(f'<path stroke="#FFB703" stroke-width="5" stroke-linecap="round" d="M{60 + 36 * c},{52 + 36 * s} '
                   f'L{60 + 48 * c},{52 + 48 * s}"/>'
                   for c, s in [(1, 0), (-1, 0), (0, 1), (0, -1), (.7, .7), (-.7, .7), (.7, -.7), (-.7, -.7)])
    city = ('<g fill="#A9D3F5">'
            '<rect x="262" y="96" width="18" height="120"/><rect x="286" y="96" width="18" height="120"/>'
            '<rect x="310" y="96" width="18" height="120"/><path d="M252,92 L340,86 L340,98 L252,100 Z"/>'
            '<path d="M356,120 L364,120 L363,216 L357,216 Z"/><ellipse cx="360" cy="114" rx="22" ry="7"/></g>')
    palm = (f'<path class="o" fill="none" stroke-width="9" style="stroke:#8B5E3C" d="M52,232 C56,180 46,140 60,108"/>'
            f'<path class="o" fill="#6BCB77" d="M60,108 C40,90 16,96 8,112 C30,104 44,108 60,108 Z"/>'
            f'<path class="o" fill="#6BCB77" d="M60,108 C76,84 102,86 112,100 C92,96 76,100 60,108 Z"/>'
            f'<path class="o" fill="#4CAF64" d="M60,108 C50,80 60,62 76,58 C68,76 66,92 60,108 Z"/>')
    sea = '<rect x="0" y="206" width="400" height="34" fill="#7FC4F0"/><rect width="400" height="240" rx="30" fill="none"/>'
    who = person(skin="tan", outfit="#FF8C42", eyes="shades", mouth="open")
    return (backdrop("#CDEBFF") + f'<circle cx="60" cy="52" r="24" fill="#FFD166"/>' + rays + city + sea + palm
            + place(who, 112, 44, 0.8))


def scene_zombie():
    sign = (f'<rect class="o" x="70" y="88" width="10" height="150" fill="#94A3B8"/>'
            f'<rect class="o" x="18" y="62" width="118" height="34" rx="6" fill="#2E7D32"/>'
            f'<text x="77" y="85" text-anchor="middle" class="t" font-size="15" fill="#FFFFFF">ORCHARD RD</text>')
    arms = ('<rect class="o" x="-44" y="164" width="120" height="24" rx="12" fill="#7A8B99"/>'
            '<rect class="o" x="-34" y="196" width="120" height="24" rx="12" fill="#7A8B99"/>'
            '<circle class="o" cx="-48" cy="176" r="15" fill="#9ED69A"/>'
            '<circle class="o" cx="-38" cy="208" r="15" fill="#9ED69A"/>')
    torn = '<path fill="#5C6B78" d="M60,240 L70,226 L80,240 L92,224 L104,240 Z"/>'
    zombie = arms + person(skin="zombie", hair="grey", hair_style="spiky", outfit="#7A8B99",
                                                 mouth="zombie") + torn
    bubble = (f'<path class="o" fill="#FFFFFF" d="M236,22 L376,22 Q384,22 384,30 L384,60 Q384,68 376,68 L268,68 '
              f'L256,80 L258,68 L236,68 Q228,68 228,60 L228,30 Q228,22 236,22 Z"/>'
              f'<text x="306" y="51" text-anchor="middle" class="t" font-size="16" fill="{INK}">bubble tea...</text>')
    return (backdrop("#3D2C5E") + '<circle cx="356" cy="112" r="22" fill="#FFF3B0"/>'
            + stars([(30, 30, 2), (180, 40, 2.5), (210, 16, 1.5), (120, 20, 2)])
            + '<rect x="0" y="214" width="400" height="26" fill="#2A1F42"/>'
            + sign + place(zombie, 170, 70, 0.72) + bubble)


def scene_hawker():
    stripes = "".join(f'<rect x="{x}" y="14" width="40" height="40" fill="{"#E63946" if i % 2 == 0 else "#FFFFFF"}"/>'
                      for i, x in enumerate(range(20, 380, 40)))
    scallops = "".join(f'<circle cx="{x + 20}" cy="54" r="20" fill="{"#E63946" if i % 2 == 0 else "#FFFFFF"}"/>'
                       for i, x in enumerate(range(20, 380, 40)))
    awning = f'<g>{stripes}{scallops}</g><rect class="o" x="20" y="14" width="360" height="40" fill="none"/>'
    sign = (f'<rect class="o" x="262" y="96" width="120" height="50" rx="6" fill="#C0392B"/>'
            f'<text x="322" y="117" text-anchor="middle" class="t" font-size="14" fill="#FFFFFF">UNCLE\'S</text>'
            f'<text x="322" y="136" text-anchor="middle" class="t" font-size="14" fill="#FFFFFF">NOODLES</text>')
    uncle = person(skin="tan", hair="grey", hair_style="grey_side", outfit="#FFFFFF", mouth="worried")
    counter = (f'<rect class="o" x="12" y="180" width="376" height="56" rx="6" fill="#A86B3C"/>'
               f'<rect class="o" x="12" y="176" width="376" height="12" rx="4" fill="#C98B55"/>')
    bowl = (f'<path class="o" fill="#FFFFFF" d="M50,160 L120,160 Q118,186 85,186 Q52,186 50,160 Z"/>'
            f'<path fill="none" stroke="#F2C14E" stroke-width="4" d="M60,160 Q70,150 80,160 Q90,150 100,160 Q108,152 114,160"/>'
            f'<path class="o" fill="none" d="M96,150 L130,120 M104,152 L136,126"/>'
            f'<path fill="none" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round" d="M66,146 Q60,134 66,122 M84,144 Q78,130 84,116"/>')
    return backdrop("#FFE8C2") + awning + sign + place(uncle, 124, 40, 0.74) + counter + bowl


def scene_group_project():
    clock = (f'<circle class="o" cx="62" cy="64" r="34" fill="#FFFFFF"/>'
             f'<text x="62" y="72" text-anchor="middle" class="t" font-size="22" fill="#E63946">48h</text>')
    papers = "".join(f'<g transform="rotate({r} {x} {y})"><rect class="o" x="{x}" y="{y}" width="38" height="48" rx="3" '
                     f'fill="#FFFFFF"/><path class="o" fill="none" d="M{x + 7},{y + 14} L{x + 31},{y + 14} '
                     f'M{x + 7},{y + 24} L{x + 31},{y + 24} M{x + 7},{y + 34} L{x + 24},{y + 34}"/></g>'
                     for x, y, r in [(310, 30, 18), (336, 120, -14), (28, 140, -20)])
    worried = (person(skin="light", hair_style="long", outfit="#5B8DEF", mouth="worried")
               + PROPS["laptop"].replace("SKIN", SKIN["light"])
               + '<path class="o" fill="#8EC5FF" d="M170,52 C162,64 162,74 170,74 C178,74 178,64 170,52 Z"/>')
    marks = (f'<text x="262" y="60" class="t" font-size="40" fill="#E63946">!</text>'
             f'<text x="120" y="50" class="t" font-size="30" fill="#E63946">!</text>')
    return backdrop("#FFE3E3") + clock + papers + marks + place(worried, 104, 40, 0.8)


def scene_superpower():
    cape = '<path class="o" fill="#E63946" d="M64,166 L10,240 L230,240 L176,166 Z"/>'
    emblem = (f'<circle class="o" cx="120" cy="200" r="20" fill="#FFFFFF"/>'
              f'<path class="o" fill="#FFC93C" d="M124,184 L110,204 L120,204 L114,218 L132,196 L122,196 Z"/>')
    hero = cape + person(skin="brown", hair_style="spiky", outfit="#5B8DEF", mouth="open") + emblem
    bolt = '<path class="o" fill="#FFC93C" d="M{x},{y} L{a},{b} L{c},{d} L{e},{f} L{g},{h} L{i},{j} Z"/>'
    bolts = (bolt.format(x=60, y=40, a=36, b=96, c=56, d=96, e=44, f=140, g=84, h=78, i=62, j=78)
             + bolt.format(x=344, y=50, a=320, b=106, c=340, d=106, e=328, f=150, g=368, h=88, i=346, j=88))
    return (backdrop("#1F2A5C") + stars([(30, 180, 2), (120, 24, 2), (280, 20, 2.5), (370, 190, 2), (96, 200, 1.5)])
            + bolts + place(hero, 104, 40, 0.8))


def scene_headline():
    paper = (f'<g transform="rotate(-4 200 120)">'
             f'<rect class="o" x="70" y="22" width="260" height="200" rx="6" fill="#FFFFFF"/>'
             f'<text x="200" y="52" text-anchor="middle" class="t" font-size="20" fill="{INK}">THE 2035 TIMES</text>'
             f'<path class="o" fill="none" d="M86,62 L314,62"/>'
             f'<text x="200" y="94" text-anchor="middle" class="t" font-size="26" fill="#E63946">YOU DID IT!</text>'
             f'<rect class="o" x="88" y="108" width="96" height="96" rx="4" fill="#DCEBFF"/>'
             f'{place(person(skin="tan", hair_style="bun", outfit="#7C5CFF", mouth="open"), 88, 108, 0.4)}'
             f'<path class="o" fill="none" d="M198,116 L312,116 M198,132 L312,132 M198,148 L312,148 M198,164 L290,164 '
             f'M198,180 L312,180 M198,196 L270,196"/></g>')
    return backdrop("#FFF4D6") + PROPS["confetti"] + place(PROPS["confetti"], 160, 100, 1) + paper


def scene_one_tool():
    box = (f'<path class="o" fill="#E63946" d="M120,150 L280,150 L268,226 L132,226 Z"/>'
           f'<rect class="o" x="112" y="140" width="176" height="18" rx="4" fill="#C1272D"/>'
           f'<rect class="o" x="186" y="176" width="28" height="14" rx="3" fill="{GOLD}"/>')
    sparkle = "".join(f'<path stroke="#FFC93C" stroke-width="4" stroke-linecap="round" d="M{x},{y - 10} L{x},{y + 10} '
                      f'M{x - 10},{y} L{x + 10},{y}"/>' for x, y in [(40, 40), (360, 36), (200, 18)])
    items = (place(PROPS["camera"], -82, -128, 1) + place(PROPS["code"], -14, 8, 1)
             + place(PROPS["chart"], 74, 30, 1) + place(PROPS["red_cross"], 126, 70, 1))
    return backdrop("#E6F7E9") + sparkle + items + box


def scene_mrt():
    tunnel = '<path fill="#3B3F5C" d="M30,240 L30,110 C30,20 370,20 370,110 L370,240 Z"/>'
    train = (f'<rect class="o" x="112" y="52" width="176" height="166" rx="26" fill="#F1F5F9"/>'
             f'<rect class="o" x="128" y="70" width="144" height="70" rx="12" fill="#1E293B"/>'
             f'<circle cx="168" cy="112" r="12" fill="#64748B"/><circle cx="232" cy="112" r="12" fill="#64748B"/>'
             f'<rect x="112" y="152" width="176" height="14" fill="#E63946"/>'
             f'<circle class="o" cx="146" cy="190" r="10" fill="#FFE08A"/><circle class="o" cx="254" cy="190" r="10" fill="#FFE08A"/>')
    rails = '<path stroke="#94A3B8" stroke-width="6" d="M60,232 L340,232"/>'
    alert = (f'<circle class="o" cx="314" cy="56" r="26" fill="#FFFFFF"/>'
             f'<text x="314" y="68" text-anchor="middle" class="t" font-size="34" fill="#E63946">!</text>'
             f'<text x="20" y="40" class="t" font-size="20" fill="#FFF3B0">30 min...</text>')
    return backdrop("#22243A") + tunnel + rails + train + alert


def scene_windfall():
    bag = (f'<path class="o" fill="#C9A66B" d="M262,96 C230,120 222,214 300,216 C378,214 370,120 338,96 Z"/>'
           f'<path class="o" fill="#B08D57" d="M272,96 L328,96 L316,78 L284,78 Z"/>'
           f'<text x="300" y="172" text-anchor="middle" class="t" font-size="30" fill="#2F6B4F">S$</text>'
           f'<text x="300" y="198" text-anchor="middle" class="t" font-size="16" fill="#2F6B4F">10,000</text>')
    coins = place(PROPS["coins"], 172, 12, 1)
    happy = person(skin="brown", hair_style="curly", outfit="#2EC4B6", mouth="open")
    return backdrop("#DFF7E8") + PROPS["confetti"] + place(PROPS["confetti"], 150, 80, 1) + place(happy, 10, 50, 0.78) + bag + coins


def scene_office():
    post = f'<rect class="o" x="194" y="40" width="12" height="196" rx="3" fill="#8B5E3C"/>'

    def arrow(y, left, colour, text):
        if left:
            shape = f'M196,{y} L96,{y} L80,{y + 16} L96,{y + 32} L196,{y + 32} Z'
            tx = 140
        else:
            shape = f'M204,{y} L304,{y} L320,{y + 16} L304,{y + 32} L204,{y + 32} Z'
            tx = 258
        return (f'<path class="o" fill="{colour}" d="{shape}"/>'
                f'<text x="{tx}" y="{y + 22}" text-anchor="middle" class="t" font-size="14" fill="#FFFFFF">{text}</text>')

    signs = (arrow(46, True, "#6BCB77", "OUTDOORS") + arrow(76, False, "#E63946", "HOSPITAL")
             + arrow(116, True, "#7C5CFF", "LAB") + arrow(146, False, "#1F3A68", "CBD"))
    ground = '<path fill="#9ED69A" d="M0,212 Q200,192 400,212 L400,240 L0,240 Z"/>'
    clouds = ('<g fill="#FFFFFF"><circle cx="60" cy="200" r="0"/><ellipse cx="340" cy="40" rx="34" ry="14"/>'
              '<ellipse cx="60" cy="190" rx="30" ry="12"/></g>')
    return backdrop("#DCEFFF") + clouds + ground + post + signs


def scene_friend():
    phone = (f'<rect class="o" x="146" y="22" width="108" height="200" rx="20" fill="#1E293B"/>'
             f'<rect x="156" y="40" width="88" height="164" rx="10" fill="#8EC5FF"/>'
             f'<circle class="o" cx="200" cy="88" r="22" fill="#FFC93C"/>'
             f'<path fill="{INK}" d="M192,84 a3,3 0 1,0 0.1,0 M208,84 a3,3 0 1,0 0.1,0"/>'
             f'<path class="o" fill="none" d="M192,100 Q200,94 208,100"/>'
             f'<text x="200" y="132" text-anchor="middle" class="t" font-size="13" fill="{INK}">Bestie calling</text>'
             f'<circle class="o" cx="176" cy="176" r="13" fill="#E63946"/><circle class="o" cx="224" cy="176" r="13" fill="#2EC4B6"/>')
    buzz = ('<path fill="none" stroke="#FFF3B0" stroke-width="4" stroke-linecap="round" '
            'd="M124,80 Q114,100 124,120 M108,72 Q94,100 108,128 M276,80 Q286,100 276,120 M292,72 Q306,100 292,128"/>')
    moon = '<circle cx="340" cy="50" r="24" fill="#FFF3B0"/><circle cx="352" cy="42" r="22" fill="#25275A"/>'
    return backdrop("#25275A") + stars([(40, 40, 2), (90, 190, 2), (320, 200, 2.5), (60, 120, 1.5)]) + moon + buzz + phone


def scene_ai_half():
    human = person(skin="tan", hair_style="short", outfit="#5B8DEF", mouth="smile")
    robot = (f'<rect class="o" x="44" y="150" width="152" height="92" rx="30" fill="#B8C4D6"/>'
             f'<rect class="o" x="108" y="116" width="24" height="40" fill="#94A3B8"/>'
             f'<rect class="o" x="76" y="48" width="88" height="88" rx="20" fill="#CBD5E1"/>'
             f'<circle class="o" cx="138" cy="94" r="11" fill="#2EC4B6"/>'
             f'<rect class="o" x="124" y="114" width="28" height="10" rx="3" fill="#64748B"/>'
             f'<path class="o" fill="none" d="M150,48 L156,28"/><circle class="o" cx="157" cy="24" r="6" fill="#FF6B6B"/>'
             f'<circle cx="150" cy="190" r="6" fill="#2EC4B6"/><circle cx="170" cy="210" r="6" fill="#FFC93C"/>')
    split = ('<defs><clipPath id="lefthalf"><rect x="0" y="0" width="120" height="240"/></clipPath>'
             '<clipPath id="righthalf"><rect x="120" y="0" width="120" height="240"/></clipPath></defs>'
             f'<g clip-path="url(#lefthalf)">{human}</g><g clip-path="url(#righthalf)">{robot}</g>'
             f'<path stroke="{INK}" stroke-width="3" stroke-dasharray="6 6" d="M120,10 L120,240"/>')
    circuits = ('<path fill="none" stroke="#B49CFF" stroke-width="4" stroke-linecap="round" '
                'd="M300,40 L340,40 L340,80 M320,120 L370,120 M300,180 L340,180 L340,210"/>'
                '<circle cx="340" cy="80" r="5" fill="#B49CFF"/><circle cx="370" cy="120" r="5" fill="#B49CFF"/>')
    heart = '<path fill="#FF6B9A" d="M70,90 C46,72 46,50 60,50 C66,50 70,56 70,60 C70,56 74,50 80,50 C94,50 94,72 70,90 Z"/>'
    return backdrop("#EDE1FF") + circuits + heart + place(split, 92, 6, 0.92)


def scene_big_mistake():
    report = (f'<g transform="rotate(3 200 120)">'
              f'<rect class="o" x="104" y="20" width="190" height="206" rx="6" fill="#FFFFFF"/>'
              f'<text x="199" y="48" text-anchor="middle" class="t" font-size="16" fill="{INK}">ANNUAL REPORT</text>'
              f'<rect x="124" y="120" width="18" height="40" fill="#5B8DEF"/><rect x="150" y="96" width="18" height="64" fill="#5B8DEF"/>'
              f'<rect x="176" y="80" width="18" height="80" fill="#5B8DEF"/>'
              f'<path class="o" fill="none" d="M124,176 L274,176 M124,192 L274,192 M124,208 L240,208"/>'
              f'<text x="244" y="132" text-anchor="middle" class="t" font-size="18" fill="{INK}">$9,999?</text>'
              f'<ellipse cx="244" cy="126" rx="40" ry="18" fill="none" stroke="#E63946" stroke-width="4"/></g>')
    clock = (f'<circle class="o" cx="56" cy="60" r="30" fill="#FFFFFF"/>'
             f'<text x="56" y="67" text-anchor="middle" class="t" font-size="17" fill="#E63946">1 HR</text>')
    return backdrop("#FFF0E6") + clock + report + place(PROPS["magnifier"], 140, 0, 1)


def scene_movie_night():
    screen = (f'<rect class="o" x="92" y="18" width="216" height="128" rx="8" fill="#DDE7FF"/>'
              f'<circle cx="200" cy="82" r="30" fill="#FFFFFF" opacity="0.9"/>'
              f'<path fill="#E63946" d="M190,66 L216,82 L190,98 Z"/>')
    curtains = ('<path class="o" fill="#B5179E" d="M40,10 L92,10 Q86,90 96,160 L40,160 Z"/>'
                '<path class="o" fill="#B5179E" d="M360,10 L308,10 Q314,90 304,160 L360,160 Z"/>')
    popcorn = ("".join(f'<circle class="o" cx="{x}" cy="{y}" r="11" fill="#FFF3C4"/>'
                       for x, y in [(62, 168), (80, 160), (98, 168), (72, 176), (90, 176)])
               + '<path class="o" fill="#E63946" d="M52,176 L108,176 L100,234 L60,234 Z"/>'
               + '<path fill="#FFFFFF" d="M66,176 L74,176 L72,234 L66,234 Z M84,176 L92,176 L90,234 L84,234 Z"/>')
    cup = ('<path class="o" fill="#5B8DEF" d="M300,178 L340,178 L334,234 L306,234 Z"/>'
           '<path class="o" fill="none" d="M326,178 L334,152 L344,150"/>')
    seats = "".join(f'<rect x="{x}" y="196" width="34" height="44" rx="10" fill="#3A2E5C"/>' for x in [130, 170, 210, 250])
    return backdrop("#1B1B3A") + curtains + screen + seats + popcorn + cup


def scene_job_offers():
    def envelope(angle, seal):
        return (f'<g transform="rotate({angle} 200 260)">'
                f'<rect class="o" x="150" y="70" width="100" height="70" rx="6" fill="#FFFFFF"/>'
                f'<path class="o" fill="none" d="M150,72 L200,110 L250,72"/>'
                f'<circle class="o" cx="200" cy="110" r="9" fill="{seal}"/></g>')
    sparkle = "".join(f'<path stroke="#FFC93C" stroke-width="4" stroke-linecap="round" d="M{x},{y - 10} L{x},{y + 10} '
                      f'M{x - 10},{y} L{x + 10},{y}"/>' for x, y in [(50, 50), (350, 46), (40, 170), (360, 170)])
    return (backdrop("#FFF4D6") + sparkle + envelope(-24, "#E63946") + envelope(-8, "#5B8DEF")
            + envelope(8, "#6BCB77") + envelope(24, GOLD)
            + f'<text x="200" y="226" text-anchor="middle" class="t" font-size="20" fill="{INK}">4 OFFERS!</text>')


def scene_workshop():
    board = (f'<rect class="o" x="24" y="18" width="210" height="140" rx="6" fill="#FFFFFF"/>'
             f'<text x="129" y="46" text-anchor="middle" class="t" font-size="15" fill="{INK}">TODAY\'S WORKSHOP</text>'
             f'<circle class="o" cx="129" cy="92" r="22" fill="#FFE08A"/>'
             f'<rect class="o" x="119" y="112" width="20" height="14" rx="3" fill="#94A3B8"/>'
             f'<path stroke="#FFC93C" stroke-width="4" stroke-linecap="round" d="M88,92 L98,92 M160,92 L170,92 M129,56 L129,64"/>')
    pointer = f'<path stroke="#8B5E3C" stroke-width="5" stroke-linecap="round" d="M244,170 L196,112"/>'
    audience = "".join(f'<circle class="o" cx="{x}" cy="214" r="16" fill="{c}"/>'
                       for x, c in [(44, "#2A2A2A"), (84, "#5A3A24"), (124, "#2A2A2A"), (164, "#8E3B2E")])
    teacher = person(skin="brown", hair_style="bun", outfit="#6BCB77", collar="shirt", mouth="open")
    return backdrop("#E6F7E9") + board + place(teacher, 206, 44, 0.8) + pointer + audience


def scene_ikea():
    box = (f'<rect class="o" x="24" y="122" width="196" height="102" rx="6" fill="#C9A66B"/>'
           f'<rect x="24" y="164" width="196" height="16" fill="#B08D57"/>'
           f'<text x="122" y="152" text-anchor="middle" class="t" font-size="20" fill="#5A3A24">FLAT-PACK</text>'
           f'<path class="o" fill="none" d="M190,196 L190,212 M184,202 L190,196 L196,202"/>')
    allen = f'<path fill="none" stroke="#64748B" stroke-width="7" stroke-linecap="round" d="M60,92 L100,92 L100,74"/>'
    screws = "".join(f'<rect class="o" x="{x}" y="{y}" width="7" height="18" rx="2" fill="#CBD5E1" transform="rotate(30 {x} {y})"/>'
                     for x, y in [(140, 84), (160, 100), (178, 80)])
    confused = person(skin="brown", hair_style="curly", outfit="#FFC93C", mouth="worried")
    marks = (f'<text x="236" y="58" class="t" font-size="34" fill="#7C5CFF">?</text>'
             f'<text x="360" y="44" class="t" font-size="26" fill="#7C5CFF">?</text>')
    return backdrop("#DCEFFF") + allen + screws + box + place(confused, 214, 50, 0.78) + marks


def scene_first_week():
    banner = (f'<rect class="o" x="24" y="18" width="200" height="40" rx="8" fill="#FF6B9A"/>'
              f'<text x="124" y="45" text-anchor="middle" class="t" font-size="20" fill="#FFFFFF">WELCOME!</text>')
    desk = (f'<rect class="o" x="20" y="176" width="230" height="16" rx="4" fill="#C98B55"/>'
            f'<rect class="o" x="40" y="192" width="12" height="44" fill="#A86B3C"/><rect class="o" x="218" y="192" width="12" height="44" fill="#A86B3C"/>'
            f'<rect class="o" x="60" y="118" width="96" height="58" rx="6" fill="#1E293B"/>'
            f'<text x="108" y="153" text-anchor="middle" class="t" font-size="16" fill="#7CFC9A">Hello!</text>'
            f'<rect class="o" x="96" y="176" width="24" height="6" fill="#94A3B8"/>'
            f'<path class="o" fill="#6BCB77" d="M190,176 C176,150 184,128 196,120 C206,132 210,152 196,176 Z"/>'
            f'<rect class="o" x="182" y="160" width="28" height="18" rx="4" fill="#E4572E"/>')
    newbie = person(skin="light", hair_style="bun", outfit="#5B8DEF", collar="shirt", mouth="open")
    return backdrop("#FFF0F5") + PROPS["confetti"] + banner + desk + place(newbie, 226, 52, 0.76)


def scene_school_project():
    board = (f'<rect class="o" x="20" y="20" width="200" height="120" rx="6" fill="#2F6B4F"/>'
             f'<text x="120" y="62" text-anchor="middle" class="t" font-size="18" fill="#FFFFFF">PROJECT DAY</text>'
             f'<path fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" d="M50,100 L80,84 L110,104 L140,78 L180,92"/>')
    items = place(PROPS["flask"], -118, -4, 1) + place(PROPS["palette"], -36, -6, 1) + place(PROPS["mic"], 48, -2, 1)
    books = (f'<rect class="o" x="276" y="196" width="70" height="14" rx="3" fill="#5B8DEF"/>'
             f'<rect class="o" x="282" y="182" width="62" height="14" rx="3" fill="#FFC93C"/>'
             f'<rect class="o" x="272" y="210" width="78" height="14" rx="3" fill="#E4572E"/>')
    return backdrop("#E6F7E9") + board + items + books


def scene_best_workday():
    trophy = (f'<path class="o" fill="{GOLD}" d="M282,40 L346,40 L340,92 Q314,116 288,92 Z"/>'
              f'<path class="o" fill="none" d="M282,52 Q262,52 266,72 Q270,86 288,88 M346,52 Q366,52 362,72 Q358,86 340,88"/>'
              f'<rect class="o" x="304" y="108" width="20" height="24" fill="{GOLD}"/>'
              f'<rect class="o" x="286" y="130" width="56" height="16" rx="3" fill="#8B5E3C"/>'
              f'<text x="314" y="80" text-anchor="middle" class="t" font-size="20" fill="#8B5E3C">#1</text>')
    hero = person(skin="brown", hair_style="short", outfit="#1F3A68", collar="suit", shirt="#E4572E", mouth="open")
    sparkle = "".join(f'<path stroke="#FFC93C" stroke-width="4" stroke-linecap="round" d="M{x},{y - 10} L{x},{y + 10} '
                      f'M{x - 10},{y} L{x + 10},{y}"/>' for x, y in [(250, 40), (370, 150), (40, 50)])
    return backdrop("#FFF4D6") + sparkle + PROPS["confetti"] + trophy + place(hero, 30, 50, 0.8)


def scene_promotion():
    stairs = "".join(f'<rect class="o" x="{40 + i * 56}" y="{196 - i * 34}" width="56" height="{44 + i * 34}" fill="#9CC9EE"/>'
                     for i in range(4))
    arrow = ('<path fill="none" stroke="#2EC4B6" stroke-width="7" stroke-linecap="round" d="M60,150 L230,40"/>'
             '<path fill="#2EC4B6" d="M214,30 L244,30 L232,58 Z"/>')
    doors = (f'<rect class="o" x="282" y="40" width="46" height="70" rx="4" fill="#7C5CFF"/>'
             f'<text x="305" y="80" text-anchor="middle" class="t" font-size="12" fill="#FFFFFF">TEAM</text>'
             f'<rect class="o" x="338" y="40" width="46" height="70" rx="4" fill="#E4572E"/>'
             f'<text x="361" y="80" text-anchor="middle" class="t" font-size="11" fill="#FFFFFF">EXPERT</text>'
             f'<text x="333" y="140" text-anchor="middle" class="t" font-size="34" fill="#7C5CFF">?</text>')
    climber = person(skin="tan", hair_style="long", outfit="#2EC4B6", collar="shirt")
    return backdrop("#E1F0FF") + stairs + arrow + doors + place(climber, 196, 120, 0.5)


SCENES = {
    "saturday": scene_saturday, "zombie": scene_zombie, "hawker": scene_hawker,
    "group_project": scene_group_project, "superpower": scene_superpower, "headline": scene_headline,
    "one_tool": scene_one_tool, "mrt": scene_mrt, "windfall": scene_windfall, "office": scene_office,
    "friend": scene_friend, "ai_half": scene_ai_half, "big_mistake": scene_big_mistake,
    "movie_night": scene_movie_night, "job_offers": scene_job_offers, "workshop": scene_workshop,
    "ikea": scene_ikea, "first_week": scene_first_week, "school_project": scene_school_project,
    "best_workday": scene_best_workday, "promotion": scene_promotion,
}


def question_picture(question_id, width=360):
    css = f"width:{width}px;max-width:100%;border-radius:24px;display:block;margin:0 auto;"
    custom = IMAGES / "questions" / f"{question_id}.png"
    if custom.exists():
        return png_img_tag(custom, css)
    if question_id not in SCENES:
        return ""
    return to_img_tag(svg(400, 240, SCENES[question_id]()), css)
