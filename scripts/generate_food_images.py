"""Generates crisp, appetizing, dish-specific SVG food illustrations for FoodWise catalog."""

from __future__ import annotations

from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent.parent / "frontend" / "public" / "images" / "food"


def _wrap(bg1: str, bg2: str, body: str, label: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 240" role="img" aria-label="{label}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{bg1}"/>
      <stop offset="100%" stop-color="{bg2}"/>
    </linearGradient>
    <radialGradient id="plate" cx="50%" cy="45%" r="55%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="85%" stop-color="#f5efe6"/>
      <stop offset="100%" stop-color="#e5dccf"/>
    </radialGradient>
    <filter id="shadow" x="-15%" y="-15%" width="130%" height="130%">
      <feDropShadow dx="0" dy="6" stdDeviation="6" flood-color="#2c1810" flood-opacity="0.18"/>
    </filter>
  </defs>
  <rect width="400" height="240" fill="url(#bg)"/>
  <circle cx="340" cy="40" r="70" fill="#ffffff" opacity="0.12"/>
  <circle cx="60" cy="200" r="55" fill="#ffffff" opacity="0.10"/>
  {body}
</svg>"""


DISH_SVGS = {
    "dosa.svg": _wrap(
        "#fff3db",
        "#fde0aa",
        """
        <ellipse cx="200" cy="128" rx="135" ry="74" fill="url(#plate)" filter="url(#shadow)"/>
        <ellipse cx="200" cy="128" rx="116" ry="60" fill="none" stroke="#e4d6c2" stroke-width="2"/>
        <path d="M88 140 Q190 62 315 112 Q275 162 115 162 Z" fill="#d9822b" filter="url(#shadow)"/>
        <path d="M96 138 Q192 72 304 114 Q248 144 122 146 Z" fill="#eda548"/>
        <path d="M126 132 Q195 92 276 116" fill="none" stroke="#b96418" stroke-width="3" stroke-linecap="round" opacity="0.6"/>
        <circle cx="132" cy="96" r="22" fill="#f9f7f2" stroke="#d9cfc1" stroke-width="2"/>
        <circle cx="132" cy="96" r="17" fill="#f1ead8"/>
        <circle cx="132" cy="94" r="3" fill="#2e7d32"/>
        <circle cx="182" cy="86" r="22" fill="#f9f7f2" stroke="#d9cfc1" stroke-width="2"/>
        <circle cx="182" cy="86" r="17" fill="#d85b1c"/>
        <circle cx="232" cy="90" r="18" fill="#f9f7f2" stroke="#d9cfc1" stroke-width="2"/>
        <circle cx="232" cy="90" r="14" fill="#e65100"/>
        """,
        "Masala Dosa",
    ),
    "idli-vada.svg": _wrap(
        "#fff7e6",
        "#fce4b8",
        """
        <ellipse cx="200" cy="126" rx="132" ry="74" fill="url(#plate)" filter="url(#shadow)"/>
        <ellipse cx="145" cy="118" rx="34" ry="26" fill="#ffffff" stroke="#ebe3d5" stroke-width="2" filter="url(#shadow)"/>
        <ellipse cx="185" cy="144" rx="34" ry="26" fill="#faf8f5" stroke="#ebe3d5" stroke-width="2" filter="url(#shadow)"/>
        <circle cx="255" cy="128" r="30" fill="#c97122" filter="url(#shadow)"/>
        <circle cx="255" cy="128" r="25" fill="#de8b35"/>
        <circle cx="255" cy="128" r="9" fill="#f5efe6"/>
        <circle cx="210" cy="88" r="20" fill="#d85b1c" stroke="#fff" stroke-width="3"/>
        <circle cx="262" cy="82" r="16" fill="#f0ead6" stroke="#fff" stroke-width="3"/>
        <circle cx="262" cy="82" r="4" fill="#2e8b57"/>
        """,
        "Idli Vada Combo",
    ),
    "biryani.svg": _wrap(
        "#fde8d7",
        "#f9c69b",
        """
        <circle cx="200" cy="126" r="82" fill="#b85d28" filter="url(#shadow)"/>
        <circle cx="200" cy="126" r="72" fill="#fff6df"/>
        <circle cx="200" cy="126" r="65" fill="#f6d57a"/>
        <path d="M150 112 Q200 72 252 114 Q236 164 162 160 Z" fill="#f2b84b"/>
        <g stroke="#fff9eb" stroke-width="2.5" stroke-linecap="round">
          <line x1="168" y1="106" x2="176" y2="112"/><line x1="194" y1="98" x2="203" y2="103"/>
          <line x1="218" y1="108" x2="226" y2="115"/><line x1="180" y1="134" x2="190" y2="138"/>
          <line x1="210" y1="136" x2="220" y2="130"/><line x1="160" y1="126" x2="168" y2="132"/>
        </g>
        <path d="M175 118 Q195 108 212 122" fill="none" stroke="#8d4316" stroke-width="3.5" stroke-linecap="round"/>
        <ellipse cx="202" cy="122" rx="10" ry="5" fill="#2e8b57" transform="rotate(-20 202 122)"/>
        <ellipse cx="214" cy="116" rx="9" ry="4" fill="#3da368" transform="rotate(25 214 116)"/>
        <circle cx="232" cy="142" r="7" fill="#c62828"/>
        """,
        "Biryani",
    ),
    "curry-naan.svg": _wrap(
        "#ffe5d4",
        "#f8bfa0",
        """
        <circle cx="236" cy="128" r="68" fill="#4a3728" filter="url(#shadow)"/>
        <circle cx="236" cy="128" r="58" fill="#d9541e"/>
        <circle cx="236" cy="128" r="46" fill="#e86b2a"/>
        <rect x="212" y="108" width="16" height="14" rx="4" fill="#fff4e0"/>
        <rect x="242" y="114" width="18" height="14" rx="4" fill="#fff4e0"/>
        <rect x="226" y="136" width="16" height="14" rx="4" fill="#fff4e0"/>
        <path d="M214 128 Q236 112 256 128 Q236 144 222 132" fill="none" stroke="#fff8ee" stroke-width="3.5" stroke-linecap="round"/>
        <circle cx="236" cy="126" r="4" fill="#2e8b57"/>
        <path d="M74 148 Q95 72 156 84 Q172 140 120 170 Q80 172 74 148 Z" fill="#e8c07d" filter="url(#shadow)"/>
        <ellipse cx="118" cy="116" rx="8" ry="5" fill="#b87635" opacity="0.5"/>
        <ellipse cx="132" cy="138" rx="9" ry="5" fill="#b87635" opacity="0.45"/>
        <circle cx="115" cy="128" r="2.5" fill="#2e8b57"/>
        <circle cx="136" cy="118" r="2.5" fill="#2e8b57"/>
        """,
        "Curry and Naan",
    ),
    "pizza.svg": _wrap(
        "#fde7e2",
        "#f9c5b8",
        """
        <circle cx="200" cy="124" r="84" fill="#b57c4a" filter="url(#shadow)"/>
        <circle cx="200" cy="124" r="76" fill="#e3a857"/>
        <circle cx="200" cy="124" r="64" fill="#d93829"/>
        <circle cx="200" cy="124" r="58" fill="#ffd97d"/>
        <g stroke="#d4953f" stroke-width="2" opacity="0.65">
          <line x1="200" y1="60" x2="200" y2="188"/><line x1="136" y1="124" x2="264" y2="124"/>
          <line x1="155" y1="79" x2="245" y2="169"/><line x1="245" y1="79" x2="155" y2="169"/>
        </g>
        <circle cx="176" cy="100" r="9" fill="#c9362b"/><circle cx="226" cy="102" r="9" fill="#c9362b"/>
        <circle cx="174" cy="146" r="9" fill="#c9362b"/><circle cx="226" cy="148" r="9" fill="#c9362b"/>
        <ellipse cx="200" cy="124" rx="10" ry="6" fill="#2e8b57" transform="rotate(-25 200 124)"/>
        <circle cx="212" cy="122" r="5" fill="#fffdf7"/>
        """,
        "Artisan Pizza",
    ),
    "pasta.svg": _wrap(
        "#fff0e0",
        "#fdd4ae",
        """
        <circle cx="200" cy="126" r="82" fill="url(#plate)" filter="url(#shadow)"/>
        <circle cx="200" cy="126" r="64" fill="#f7efe4"/>
        <path d="M148 128 Q175 82 225 96 Q258 126 226 158 Q175 170 148 128 Z" fill="#f2b84b"/>
        <g fill="none" stroke="#ffd98a" stroke-width="7" stroke-linecap="round">
          <path d="M162 114 Q198 92 234 114"/><path d="M158 130 Q200 112 240 132"/><path d="M168 144 Q202 132 230 146"/>
        </g>
        <circle cx="178" cy="112" r="8" fill="#d93829"/><circle cx="224" cy="134" r="8" fill="#d93829"/>
        <ellipse cx="204" cy="116" rx="11" ry="5" fill="#2e8b57" transform="rotate(-18 204 116)"/>
        """,
        "Italian Pasta",
    ),
    "chinese-wok.svg": _wrap(
        "#fee8e4",
        "#fbc7bd",
        """
        <path d="M116 116 Q200 205 284 116 Z" fill="#2d2926" filter="url(#shadow)"/>
        <ellipse cx="200" cy="116" rx="84" ry="28" fill="#3e3935"/>
        <ellipse cx="200" cy="116" rx="74" ry="22" fill="#f3c46b"/>
        <g fill="none" stroke="#d98a2b" stroke-width="4" stroke-linecap="round">
          <path d="M144 112 Q180 96 226 114"/><path d="M152 122 Q200 106 248 122"/><path d="M165 130 Q202 118 238 128"/>
        </g>
        <circle cx="172" cy="110" r="6" fill="#d93829"/><circle cx="224" cy="112" r="6" fill="#d93829"/>
        <circle cx="198" cy="108" r="5" fill="#2e8b57"/>
        <line x1="230" y1="60" x2="310" y2="108" stroke="#8d5524" stroke-width="4.5" stroke-linecap="round"/>
        <line x1="222" y1="72" x2="306" y2="116" stroke="#a66a35" stroke-width="4.5" stroke-linecap="round"/>
        """,
        "Chinese Noodles and Wok",
    ),
    "burger-wrap.svg": _wrap(
        "#fff3d6",
        "#fad896",
        """
        <ellipse cx="200" cy="176" rx="120" ry="22" fill="#d6c5ae" opacity="0.5"/>
        <path d="M132 108 Q200 46 268 108 Z" fill="#e0943e" filter="url(#shadow)"/>
        <ellipse cx="178" cy="84" rx="4" ry="2" fill="#fff6e0"/><ellipse cx="204" cy="76" rx="4" ry="2" fill="#fff6e0"/>
        <path d="M126 114 Q145 104 164 114 Q182 124 200 114 Q218 104 236 114 Q255 124 274 114" fill="none" stroke="#3ca35a" stroke-width="8" stroke-linecap="round"/>
        <rect x="132" y="120" width="136" height="10" rx="5" fill="#d93829"/>
        <polygon points="134,130 266,130 250,144 200,136 150,144" fill="#ffc436"/>
        <rect x="130" y="136" width="140" height="18" rx="9" fill="#6b3b24"/>
        <path d="M134 156 L266 156 Q266 174 248 174 L152 174 Q134 174 134 156 Z" fill="#d98b36"/>
        """,
        "Gourmet Burger",
    ),
    "salad-bowl.svg": _wrap(
        "#e6f7ed",
        "#c2ebd4",
        """
        <circle cx="200" cy="126" r="80" fill="#ffffff" filter="url(#shadow)"/>
        <circle cx="200" cy="126" r="68" fill="#eaf5ee"/>
        <circle cx="170" cy="116" r="24" fill="#43a047"/>
        <circle cx="224" cy="114" r="24" fill="#66bb6a"/>
        <circle cx="198" cy="146" r="24" fill="#2e7d32"/>
        <ellipse cx="182" cy="124" rx="18" ry="11" fill="#9ccc65" transform="rotate(-25 182 124)"/>
        <circle cx="218" cy="136" r="14" fill="#f5d061"/>
        <circle cx="172" cy="140" r="8" fill="#e53935"/><circle cx="228" cy="118" r="8" fill="#e53935"/>
        """,
        "Healthy Salad Power Bowl",
    ),
    "soup-bowl.svg": _wrap(
        "#fff2e6",
        "#fbd7ba",
        """
        <path d="M174 58 Q166 44 176 32" fill="none" stroke="#d97745" stroke-width="3" stroke-linecap="round" opacity="0.5"/>
        <path d="M202 54 Q194 40 204 28" fill="none" stroke="#d97745" stroke-width="3" stroke-linecap="round" opacity="0.5"/>
        <circle cx="200" cy="132" r="74" fill="#f8f5f0" filter="url(#shadow)"/>
        <circle cx="200" cy="132" r="60" fill="#d85b22"/>
        <circle cx="200" cy="132" r="52" fill="#e66e2c"/>
        <circle cx="182" cy="126" r="8" fill="#fff3e0"/><circle cx="216" cy="138" r="7" fill="#fff3e0"/>
        <ellipse cx="200" cy="124" rx="10" ry="5" fill="#2e8b57"/>
        """,
        "Hot Soup Bowl",
    ),
    "gulab-jamun.svg": _wrap(
        "#fde8f0",
        "#fac7da",
        """
        <circle cx="200" cy="126" r="78" fill="url(#plate)" filter="url(#shadow)"/>
        <circle cx="200" cy="126" r="64" fill="#f9d89c" opacity="0.55"/>
        <circle cx="176" cy="116" r="24" fill="#7d3812" filter="url(#shadow)"/>
        <circle cx="226" cy="118" r="24" fill="#8b4016" filter="url(#shadow)"/>
        <circle cx="200" cy="150" r="24" fill="#78340f" filter="url(#shadow)"/>
        <ellipse cx="176" cy="104" rx="5" ry="2.5" fill="#7cb342"/>
        <ellipse cx="226" cy="106" rx="5" ry="2.5" fill="#7cb342"/>
        """,
        "Gulab Jamun and Indian Sweets",
    ),
    "chocolate-dessert.svg": _wrap(
        "#f7e6ea",
        "#e9c4cf",
        """
        <ellipse cx="200" cy="140" rx="122" ry="62" fill="url(#plate)" filter="url(#shadow)"/>
        <polygon points="145,104 225,88 262,126 182,146" fill="#4e2a1e" filter="url(#shadow)"/>
        <polygon points="145,104 182,146 182,174 145,132" fill="#3a1d14"/>
        <polygon points="182,146 262,126 262,154 182,174" fill="#5e3426"/>
        <circle cx="204" cy="96" r="24" fill="#fff7e8" filter="url(#shadow)"/>
        <circle cx="204" cy="72" r="5" fill="#d93829"/>
        """,
        "Chocolate Brownie and Gelato",
    ),
    "thali-meals.svg": _wrap(
        "#eaf7ea",
        "#cbe8cb",
        """
        <circle cx="200" cy="124" r="84" fill="#d5dce0" filter="url(#shadow)"/>
        <circle cx="200" cy="124" r="76" fill="#eef2f5"/>
        <circle cx="200" cy="144" r="30" fill="#ffffff"/>
        <circle cx="152" cy="96" r="18" fill="#d85b1c" stroke="#fff" stroke-width="2"/>
        <circle cx="200" cy="82" r="18" fill="#f1b434" stroke="#fff" stroke-width="2"/>
        <circle cx="248" cy="96" r="18" fill="#3b873e" stroke="#fff" stroke-width="2"/>
        <circle cx="148" cy="142" r="16" fill="#f9f5eb" stroke="#fff" stroke-width="2"/>
        <circle cx="252" cy="142" r="16" fill="#e67e22" stroke="#fff" stroke-width="2"/>
        """,
        "South Indian Veg Thali Meals",
    ),
    "chicken-grill.svg": _wrap(
        "#ffe8dc",
        "#fac7af",
        """
        <ellipse cx="200" cy="128" rx="130" ry="70" fill="url(#plate)" filter="url(#shadow)"/>
        <ellipse cx="176" cy="126" rx="40" ry="26" fill="#b8441e" transform="rotate(-15 176 126)" filter="url(#shadow)"/>
        <ellipse cx="228" cy="130" rx="38" ry="24" fill="#c95226" transform="rotate(15 228 130)" filter="url(#shadow)"/>
        <circle cx="254" cy="104" r="12" fill="#f4d03f"/>
        <ellipse cx="146" cy="104" rx="10" ry="5" fill="#2e8b57" transform="rotate(-30 146 104)"/>
        """,
        "Spiced Grilled Chicken",
    ),
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for fname, svg in DISH_SVGS.items():
        (OUT_DIR / fname).write_text(svg, encoding="utf-8")
    print(f"Generated {len(DISH_SVGS)} dish SVG images in {OUT_DIR}")


if __name__ == "__main__":
    main()
