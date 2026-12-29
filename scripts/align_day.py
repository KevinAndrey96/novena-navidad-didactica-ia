#!/usr/bin/env python3
"""Align one novena day to its traditional consideration, missions and foods.

Rewrites days/day_NN.json and adds day_variants[N] to assets/storyboard/{s4,s8,s9}/story.json,
following the structure used for Day 3 (D-059).

Usage: .venv/bin/python scripts/align_day.py --day 4 [--dry-run]

Day-specific content lives in DAY_CONFIG below (page split, illustration prompts, question).
"""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NUMBER_WORDS = {1: "uno", 2: "dos", 3: "tres", 4: "cuatro", 5: "cinco", 6: "seis", 7: "siete", 8: "ocho", 9: "nueve"}
ORDINAL_WORDS = {1: "primer", 2: "segundo", 3: "tercer", 4: "cuarto", 5: "quinto", 6: "sexto", 7: "séptimo", 8: "octavo", 9: "noveno"}
READER_BY_DAY = {1: "alexander", 2: "paula_vanessa", 3: "luz_mery", 4: "kevin_andrey", 5: "alexander", 6: "paula_vanessa", 7: "luz_mery", 8: "kevin_andrey", 9: "alexander"}
FOODS_BY_DAY = {
    1: "natilla, mute santandereano, arroz con coco",
    2: "buñuelos, encocado de pescado, carne a la llanera",
    3: "tamal, cuy asado, mañoco",
    4: "ajiaco santafereño, arroz con coco, mute santandereano",
    5: "bandeja paisa, carne a la llanera, encocado de pescado",
    6: "lechona tolimense, mañoco, cuy asado",
    7: "sancocho de gallina, mute santandereano, hornado",
    8: "ponche navideño, arroz con coco, hallaca",
    9: "natilla, mañoco, cuy asado",
}

DAY_CONFIG = {
    4: {
        "theme": "Aprendemos a orar como el Niño Jesús: en silencio, con humildad y entrega total a Dios.",
        "resumen": "El Niño Jesús ora desde el seno de María: su humildad y su silencio nos enseñan a rezar.",
        "family_question": "El Niño Jesús rezó en silencio desde el seno de María. ¿Cómo podemos hacer hoy un momento de silencio en familia para estar con Dios?",
        # Sentence-level split of the traditional text into 3 book pages: (paragraph, first sentence, last sentence + 1).
        "pages": [
            [(0, 0, 4)],
            [(0, 4, 5), (1, 0, 3)],
            [(1, 3, 4), (2, 0, 99)],
        ],
        "page_titles": ["Día {day} · El Niño Jesús ora", "en el seno de María"],
        "what": {
            "S4.01": "Interior sereno de la casita de Nazaret de noche: María sentada en silencio, en oración, con una vela tenue y luz dorada suave sobre su vientre.",
            "S4.02": "Página 1 de 3 (Día 4). Izquierda: texto; derecha: el Niño Jesús en el seno de María, rodeado de un resplandor dorado suave, en silencio y adoración.",
            "S4.04": "Página 2 de 3 (Día 4). Izquierda: texto; derecha: María en profundo recogimiento, con las manos sobre su vientre, junto a una vela y un pesebre pequeño.",
            "S4.05": "Página 3 de 3 (Día 4). Izquierda: texto; derecha: una familia con los ojos cerrados en silencio frente al pesebre y la vela, uniéndose a la oración del Niño.",
            "S4.07": "Libro: la familia conversa alrededor de la mesa; pregunta del Día 4 para reflexionar en la página izquierda.",
        },
        "visual_beats": [
            "Catedral Basílica de Santa Marta iluminada al anochecer caribeño",
            "El Niño Jesús en oración silenciosa en el seno de María",
            "La familia guarda silencio y reza junto al pesebre",
        ],
        "image_prompt": "Studio Ghibli 2D hand-painted storybook illustration of the quiet interior of the little house in Nazareth at night, Mary seated in silent prayer with a soft golden glow near her womb, a single candle, deep indigo starry window, no text",
        "video_prompt": "Very slow push-in on Mary praying in silence in the candlelit house of Nazareth, soft golden glow pulsing gently, candle flicker, stars twinkling in the window",
        "book_image_prompt": "Open children's illustrated storybook seen from above on a wooden table, left page blank cream paper with floral border and NO text, right page showing a tender 2D Studio Ghibli watercolor illustration of Mary praying in silence by candlelight with a soft golden glow of the Baby Jesus within her. Warm candlelight, 16:9, no text, no letters",
        "book_video_prompt": "Very slow camera drift over the open book; golden glow and candlelight flicker softly; left page stays blank",
    },
    5: {
        "theme": "María espera ver el rostro de Jesús, y esa espera es el modelo de la vida cristiana.",
        "resumen": "María espera con alegría ver el rostro de Jesús, y esa espera nos enseña a recibirlo en nosotros.",
        "family_question": "María esperaba con alegría el momento de ver a Jesús. ¿Qué podemos esperar y preparar hoy, en familia, para recibirlo?",
        "page_titles": ["Día {day} · La espera", "de María"],
        "pages": [
            [(0, 0, 99), (1, 0, 2)],
            [(1, 2, 99), (2, 0, 99)],
            [(3, 0, 99)],
        ],
        "what": {
            "S4.01": "La Ermita de Cali iluminada al anochecer, junto al río, con un cielo índigo de diciembre.",
            "S4.02": "Página 1 de 3 (Día 5). Izquierda: texto; derecha: María en Nazaret, en silencio, esperando ver el rostro del Niño.",
            "S4.04": "Página 2 de 3 (Día 5). Izquierda: texto; derecha: María imagina el rostro de Jesús niño, joven y adulto, con una luz suave.",
            "S4.05": "Página 3 de 3 (Día 5). Izquierda: texto; derecha: una familia reunida en casa, con las manos unidas, como un Belén pequeño.",
            "S4.07": "Libro: la familia conversa alrededor de la mesa; pregunta del Día 5 para reflexionar en la página izquierda.",
        },
        "visual_beats": [
            "La Ermita de Cali iluminada al anochecer",
            "María espera en silencio ver el rostro de Jesús",
            "La familia se prepara para recibir a Jesús en casa",
        ],
        "image_prompt": "Studio Ghibli 2D hand-painted storybook illustration of Mary waiting in quiet joy inside the little house of Nazareth at night, a soft golden glow near her, a single candle, deep indigo window, no text",
        "video_prompt": "Very slow push-in on Mary waiting in silence in the candlelit house of Nazareth, soft golden glow, candle flicker, stars in the window",
        "book_image_prompt": "Open children's illustrated storybook seen from above on a wooden table, left page blank cream paper with floral border and NO text, right page showing Mary waiting in quiet joy by candlelight with a soft golden glow. Warm candlelight, 16:9, no text, no letters",
        "book_video_prompt": "Very slow camera drift over the open book; candlelight flickers softly; left page stays blank",
    },
    6: {
        "theme": "Dios conduce a María y a José a Belén, y ellos se dejan llevar.",
        "resumen": "El censo lleva a María y a José a Belén, porque allí debía nacer el Mesías.",
        "family_question": "María y José aceptaron un viaje que no habían planeado. ¿Qué cambio pequeño podemos aceptar hoy con confianza?",
        "page_titles": ["Día {day} · El censo:", "por qué Belén"],
        "pages": [
            [(0, 0, 99), (1, 0, 1)],
            [(1, 1, 99), (2, 0, 1)],
            [(2, 1, 99), (3, 0, 99)],
        ],
        "what": {
            "S4.01": "El Santuario de Las Lajas al atardecer, sobre el cañón, con luz cálida en la piedra.",
            "S4.02": "Página 1 de 3 (Día 6). Izquierda: texto; derecha: Nazaret de día y, al fondo, el camino que lleva hacia Belén.",
            "S4.04": "Página 2 de 3 (Día 6). Izquierda: texto; derecha: un edicto romano y María y José preparando el viaje, con un burro junto a la puerta.",
            "S4.05": "Página 3 de 3 (Día 6). Izquierda: texto; derecha: María y José caminan confiados, dejando que Dios marque el camino.",
            "S4.07": "Libro: la familia conversa alrededor de la mesa; pregunta del Día 6 para reflexionar en la página izquierda.",
        },
        "visual_beats": [
            "Santuario de Las Lajas al atardecer sobre el cañón",
            "El edicto del censo llama a María y a José hacia Belén",
            "María y José se dejan conducir por Dios",
        ],
        "image_prompt": "Studio Ghibli 2D hand-painted storybook illustration of a Roman census notice on a wooden door in Nazareth, Mary and Joseph preparing a humble journey with a donkey, warm late-afternoon light, no text, no readable letters",
        "video_prompt": "Slow drift from a wooden door in Nazareth to Mary and Joseph starting down a dusty road with a donkey, warm afternoon light",
        "book_image_prompt": "Open children's illustrated storybook seen from above on a wooden table, left page blank cream paper with floral border and NO text, right page showing Mary and Joseph setting out from Nazareth with a donkey. Warm light, 16:9, no text, no letters",
        "book_video_prompt": "Very slow camera drift over the open book; dust motes in warm light; left page stays blank",
    },
    7: {
        "theme": "El viaje a Belén muestra la humildad y la obediencia del Niño Jesús.",
        "resumen": "María y José viajan a Belén llevando al creador del universo, todavía no nacido.",
        "family_question": "El viaje a Belén fue largo y humilde. ¿Qué esfuerzo pequeño podemos hacer hoy por alguien de la casa?",
        "page_titles": ["Día {day} · El viaje", "a Belén"],
        "pages": [
            [(0, 0, 99)],
            [(1, 0, 99)],
            [(2, 0, 99)],
        ],
        "what": {
            "S4.01": "La Basílica del Voto Nacional de Quito al anochecer, con sus torres sobre la ciudad.",
            "S4.02": "Página 1 de 3 (Día 7). Izquierda: texto; derecha: María sobre un burro y José caminando por un camino de colinas hacia Belén.",
            "S4.04": "Página 2 de 3 (Día 7). Izquierda: texto; derecha: José cuida a María en el camino, con el cielo abierto y una luz suave.",
            "S4.05": "Página 3 de 3 (Día 7). Izquierda: texto; derecha: el camino sigue hacia Belén al atardecer, con María y José pequeños en el paisaje.",
            "S4.07": "Libro: la familia conversa alrededor de la mesa; pregunta del Día 7 para reflexionar en la página izquierda.",
        },
        "visual_beats": [
            "Basílica del Voto Nacional de Quito al anochecer",
            "María y José caminan hacia Belén con el Niño aún no nacido",
            "El camino humilde sigue entre colinas al atardecer",
        ],
        "image_prompt": "Studio Ghibli 2D hand-painted storybook illustration of Mary on a donkey and Joseph walking a hilly road toward Bethlehem at late afternoon, humble and calm, warm dust light, no text",
        "video_prompt": "Slow lateral move following Mary on a donkey and Joseph walking a hilly road, warm late-afternoon light, gentle dust",
        "book_image_prompt": "Open children's illustrated storybook seen from above on a wooden table, left page blank cream paper with floral border and NO text, right page showing Mary on a donkey and Joseph on the road to Bethlehem. Warm light, 16:9, no text, no letters",
        "book_video_prompt": "Very slow camera drift over the open book; the road illustration shifts softly; left page stays blank",
    },
    8: {
        "theme": "En Belén no hay posada, y María y José guardan la paz.",
        "resumen": "En Belén no hay posada para María y José, y aun así guardan la paz.",
        "family_question": "A María y a José les cerraron las puertas. ¿A quién podemos abrir la puerta de nuestra casa o de nuestro trato esta semana?",
        "page_titles": ["Día {day} · Sin posada", "en Belén"],
        "pages": [
            [(0, 0, 99), (1, 0, 99)],
            [(2, 0, 99)],
            [(3, 0, 99), (4, 0, 99)],
        ],
        "what": {
            "S4.01": "La Catedral de Caracas al anochecer, con la fachada cálida y el cielo ya oscuro.",
            "S4.02": "Página 1 de 3 (Día 8). Izquierda: texto; derecha: María y José frente a una puerta cerrada de un mesón en Belén.",
            "S4.04": "Página 2 de 3 (Día 8). Izquierda: texto; derecha: otra puerta que se cierra, y José mira a María con calma.",
            "S4.05": "Página 3 de 3 (Día 8). Izquierda: texto; derecha: el sol se pone detrás de los tejados de Belén y empiezan a salir las estrellas.",
            "S4.07": "Libro: la familia conversa alrededor de la mesa; pregunta del Día 8 para reflexionar en la página izquierda.",
        },
        "visual_beats": [
            "Catedral de Caracas al anochecer",
            "Una puerta de Belén se cierra ante María y José",
            "El sol se pone sobre Belén y salen las primeras estrellas",
        ],
        "image_prompt": "Studio Ghibli 2D hand-painted storybook illustration of a closed wooden inn door in Bethlehem at dusk, Mary and Joseph standing humbly outside, warm window light inside and cool blue street, no text, no readable letters",
        "video_prompt": "Slow push toward a closed inn door in Bethlehem at dusk, Mary and Joseph waiting calmly, a window glow inside",
        "book_image_prompt": "Open children's illustrated storybook seen from above on a wooden table, left page blank cream paper with floral border and NO text, right page showing a closed inn door in Bethlehem at dusk with Mary and Joseph outside. 16:9, no text, no letters",
        "book_video_prompt": "Very slow camera drift over the open book; dusk light deepens; left page stays blank",
    },
    9: {
        "theme": "En la noche de Navidad, Jesús nace en una gruta y el cielo se llena de alegría.",
        "resumen": "Jesús nace de noche en una gruta de Belén, y los ángeles y los pastores vienen a adorarlo.",
        "family_question": "Jesús nació en una gruta sencilla. ¿Cómo podemos recibir hoy a Jesús en nuestra casa, con lo que tenemos?",
        "page_titles": ["Día {day} · La noche", "de Navidad"],
        "pages": [
            [(0, 0, 99), (1, 0, 1)],
            [(1, 1, 99), (2, 0, 99)],
            [(3, 0, 99)],
        ],
        "what": {
            "S4.01": "El cerro de Monserrate en Bogotá de noche, con la iglesia iluminada sobre la ciudad.",
            "S4.02": "Página 1 de 3 (Día 9). Izquierda: texto; derecha: la gruta al pie de la colina, con María, José, el buey y el burro.",
            "S4.04": "Página 2 de 3 (Día 9). Izquierda: texto; derecha: el Niño en el pesebre, María de rodillas y José con una linterna.",
            "S4.05": "Página 3 de 3 (Día 9). Izquierda: texto; derecha: ángeles en el cielo, pastores que se acercan y una estrella al oriente.",
            "S4.07": "Libro: la familia conversa alrededor de la mesa; pregunta del Día 9 para reflexionar en la página izquierda.",
        },
        "visual_beats": [
            "Monserrate iluminado sobre Bogotá en la noche",
            "Jesús nace en la gruta, entre María, José y los animales",
            "Ángeles, pastores y la estrella celebran el nacimiento",
        ],
        "image_prompt": "Studio Ghibli 2D hand-painted storybook illustration of the nativity in a humble cave at midnight, Mary kneeling, Joseph with a small lantern, ox and donkey, Baby Jesus in the straw, warm gold light against deep blue night, no text",
        "video_prompt": "Very slow push-in on the nativity cave at midnight, lantern glow, gentle breath of the animals, stars outside",
        "book_image_prompt": "Open children's illustrated storybook seen from above on a wooden table, left page blank cream paper with floral border and NO text, right page showing the nativity in a humble cave, Mary, Joseph, ox, donkey and the Baby in the straw. Warm gold light, 16:9, no text, no letters",
        "book_video_prompt": "Very slow camera drift over the open book; lantern glow flickers; left page stays blank",
    },
}


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def dump(path: Path, data) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def split_sentences(paragraph: str) -> list[str]:
    parts = re.split(r"(?<=[.?!])\s+", paragraph.strip())
    return [p for p in parts if p]


def page_texts(paragraphs: list[str], layout: list[list[tuple[int, int, int]]]) -> list[list[str]]:
    """Return, per page, the list of paragraph strings built from the sentence ranges."""
    pages = []
    for page in layout:
        blocks = []
        for para_idx, start, stop in page:
            sentences = split_sentences(paragraphs[para_idx])
            blocks.append(" ".join(sentences[start:stop]))
        pages.append(blocks)
    return pages


def split_chunks(text: str, parts: int = 3) -> list[str]:
    """Split text into balanced chunks, cutting after punctuation (strong stops preferred)."""
    words = text.split()
    total = len(words)
    cuts = []
    for k in range(1, parts):
        target = round(total * k / parts)
        best, best_cost = None, None
        for idx in range(max((cuts[-1] if cuts else 0) + 8, target - 12), min(total - 8, target + 12)):
            word = words[idx - 1]
            if not word.endswith((",", ";", ".", "?", "!", ":")):
                continue
            strong = word.endswith((".", "?", "!", ";"))
            cost = abs(idx - target) - (6 if strong else 0)
            if best_cost is None or cost < best_cost:
                best, best_cost = idx, cost
        cuts.append(best if best is not None else target)
    bounds = [0, *cuts, total]
    return [" ".join(words[bounds[i]:bounds[i + 1]]) for i in range(parts)]


def reading_captions(chunks: list[str], first_title: str, duration: float) -> list[dict]:
    """Book + reader captions for the 3 chunks of one page (times proportional to words)."""
    total_words = sum(len(c.split()) for c in chunks) or 1
    usable = duration - 5.0
    at, captions, spoken = 1.0, [], 0
    for idx, chunk in enumerate(chunks):
        if idx:
            at = round(1.0 + usable * spoken / total_words)
        captions.append({"at": float(at), "kind": "libro", "title": first_title if idx == 0 else "", "text": chunk})
        captions.append({"at": float(at), "kind": "lector", "text": chunk})
        if idx == 0:
            captions.append({"at": 2.0, "kind": "familia", "text": "Lee una persona de la familia; los demás escuchan"})
        elif idx == 1:
            captions.append({"at": float(at + 1), "kind": "familia", "text": "Sigue leyendo la misma persona; los demás escuchan"})
        spoken += len(chunk.split())
    return captions


def build_s4_variant(day: int, title: str, cfg: dict, cons: dict, durations: dict) -> dict:
    pages = page_texts(cons["parrafos"], cfg["pages"])
    speaker = READER_BY_DAY[day]
    replace = {
        "S4.01": {
            "img": "S4-01",
            "what": cfg["what"]["S4.01"],
            "captions": [
                {"at": 0.0, "kind": "ambiente", "text": "El letrero cambia a «DÍA {day} • CONSIDERACIÓN»"},
                {"at": 1.0, "kind": "narracion", "text": f"Consideración del día {NUMBER_WORDS[day]}. {title}."},
                {"at": 1.0, "kind": "pantalla", "text": "Día {day}\n{day_title}\n{resumen}"},
                {"at": 4, "kind": "familia", "text": "Quien va a leer toma el libreto"},
            ],
        }
    }
    for shot_id, blocks in zip(("S4.02", "S4.04", "S4.05"), pages):
        chunks = split_chunks(" ".join(blocks))
        first_title = f"Día {{day}} · {title}" if shot_id == "S4.02" else ""
        replace[shot_id] = {
            "what": cfg["what"][shot_id],
            "speaker": speaker,
            "captions": reading_captions(chunks, first_title, durations[shot_id]),
        }
    replace["S4.07"] = {
        "what": cfg["what"]["S4.07"],
        "captions": [
            {"at": 1.0, "kind": "narracion", "text": "Ahora, una pregunta para reflexionar en familia."},
            {"at": 3, "kind": "libro", "title": "Para reflexionar", "text": cfg["family_question"]},
            {"at": 9, "kind": "familia", "text": "Conversen unos 5 segundos"},
            {"at": 9, "kind": "pantalla", "text": "5 s"},
        ],
    }
    return {
        "note": f"Día {day}: {title} (consideración tradicional del Día {day}).",
        "replace": replace,
    }


def build_s8_variant(day: int, missions: dict) -> dict:
    numbered = "\n".join(f"{i}. {m['texto']}" for i, m in enumerate(missions["misiones"], start=1))
    return {
        "note": f"Día {day}: {missions['note']} (assets/common/misiones_del_dia.json#by_day.{day}).",
        "replace": {
            "S8.03": {
                "what": f"Se abre una página del libro con las cuatro misiones del Día {day} juntas y sus 4 viñetas ilustradas a la derecha.",
                "captions": [
                    {"at": 0.5, "kind": "libro", "title": "", "text": numbered},
                    {"at": 0.5, "kind": "narracion", "text": "Aquí tienen las cuatro misiones de hoy. Escojan cualquiera de las que están en pantalla y comprométanse a realizarla."},
                ],
            }
        },
    }


def build_s9_variant(day: int, next_title: str) -> dict:
    foods = FOODS_BY_DAY[day]
    food_line = f"Los alimentos típicos del día se ven pequeños y suaves en el fondo (Día {day}: {foods}); nadie los menciona"
    if day == 9:
        return {
            "note": f"Día 9: platos del Día 9 ({foods}) y cierre de Navidad.",
            "replace": {
                "S9.02b": {
                    "captions": [
                        {"at": 0.0, "kind": "ambiente", "text": food_line},
                        {"at": 0.5, "kind": "pantalla", "text": "Compartamos en familia"},
                        {"at": 1.0, "kind": "familia", "text": "Cada quien puede contar algo, agradecer o compartir lo que tenga a mano"},
                    ]
                },
                "S9.04": {
                    "captions": [
                        {"at": 0.0, "kind": "ambiente", "text": "Música cálida de cierre suena de fondo mientras comparten"},
                        {"at": 0.0, "kind": "ambiente", "text": food_line},
                        {"at": 3.0, "kind": "pantalla", "text": "Compartamos en familia"},
                        {"at": 22.0, "kind": "pantalla", "text": "Disfrutemos este noveno día de novena"},
                        {"at": 42.0, "kind": "pantalla", "text": "Que la música acompañe nuestra conversación"},
                        {"at": 4.0, "kind": "familia", "text": "Comparten, conversan y agradecen juntos"},
                    ]
                },
                "S9.05": {
                    "captions": [
                        {"at": 0.5, "kind": "narracion", "text": "Feliz Navidad. Que la paz de Jesús acompañe nuestra casa."},
                        {"at": 2.5, "kind": "pantalla", "text": "¡Feliz Navidad!"},
                    ]
                },
                "S9.06": {
                    "captions": [
                        {"at": 0.0, "kind": "ambiente", "text": "Pantalla final de YouTube: lista de reproducción de los nueve días"},
                        {"at": 1.0, "kind": "pantalla", "text": "Novena de Aguinaldos"},
                        {"at": 4.0, "kind": "pantalla", "text": "¿Te gustó nuestra novena?\nCompártela con más personas para apoyarnos"},
                    ]
                },
            },
        }
    return {
        "note": f"Día {day}: platos del Día {day} ({foods}) y avance al Día {day + 1}.",
        "replace": {
            "S9.02b": {
                "captions": [
                    {"at": 0.0, "kind": "ambiente", "text": food_line},
                    {"at": 0.5, "kind": "pantalla", "text": "Compartamos en familia"},
                    {"at": 1.0, "kind": "familia", "text": "Cada quien puede contar algo, agradecer o compartir lo que tenga a mano"},
                ]
            },
            "S9.04": {
                "captions": [
                    {"at": 0.0, "kind": "ambiente", "text": "Música cálida de cierre suena de fondo mientras comparten"},
                    {"at": 0.0, "kind": "ambiente", "text": food_line},
                    {"at": 3.0, "kind": "pantalla", "text": "Compartamos en familia"},
                    {"at": 22.0, "kind": "pantalla", "text": f"Disfrutemos este {ORDINAL_WORDS[day]} día de novena"},
                    {"at": 42.0, "kind": "pantalla", "text": "Que la música acompañe nuestra conversación"},
                    {"at": 4.0, "kind": "familia", "text": "Comparten, conversan y agradecen juntos"},
                ]
            },
            "S9.05": {
                "captions": [
                    {"at": 0.5, "kind": "narracion", "text": f"Hasta mañana, en el día {NUMBER_WORDS[day + 1]} de la novena."},
                    {"at": 2.5, "kind": "pantalla", "text": f"Mañana: Día {day + 1} · {next_title}"},
                ]
            },
            "S9.06": {
                "captions": [
                    {"at": 0.0, "kind": "ambiente", "text": f"Pantalla final de YouTube: enlace al Día {day + 1} y a la lista de reproducción"},
                    {"at": 1.0, "kind": "pantalla", "text": "Novena de Aguinaldos"},
                    {"at": 4.0, "kind": "pantalla", "text": "¿Te gustó nuestra novena?\nCompártela con más personas para apoyarnos"},
                ]
            },
        },
    }


def build_day_json(day: int, title: str, cfg: dict, cons: dict, church: dict, previous: dict) -> dict:
    asset_dir = f"assets/dia_{day}"
    previous_assets = previous.get("assets", {})
    assets = dict(previous_assets)
    assets.update(
        {
            "status": "pending",
            "libro_dia_image": f"{asset_dir}/book_pages_hd/D{day}-S1-06.png",
        }
    )
    resumen = cfg["resumen"]
    beats = cfg["visual_beats"]
    return {
        "day": day,
        "title": title,
        "theme": cfg["theme"],
        "cierre_narration_es": (
            "Feliz Navidad. Que la paz de Jesús acompañe nuestra casa."
            if day == 9
            else f"Hasta mañana, en el día {NUMBER_WORDS[day + 1]} de la novena."
        ),
        "assets": assets,
        "consideracion": {
            "narration_es": " ".join(cons["parrafos"]),
            "on_screen_text": [f"Día {day}", title],
            "visual_beats": [
                {"at_s": 0, "shot": "title", "desc": beats[0]},
                {"at_s": 9, "shot": "story", "desc": beats[1]},
                {"at_s": 156, "shot": "payoff", "desc": beats[2]},
            ],
            "image_prompt": cfg["image_prompt"],
            "video_prompt": cfg["video_prompt"],
            "church_anchor_id": church["id"],
            "church_presence": "subtle_background",
        },
        "church_anchor": {
            "id": church["id"],
            "name": church["name"],
            "city": church["city"],
            "country": church["country"],
            "image": church["assets"]["image"],
            "video": church["assets"]["video"],
        },
        "misiones_source": f"assets/common/misiones_del_dia.json#by_day.{day}",
        "family_question": cfg["family_question"],
        "enunciado": f"Día {day}: {title}",
        "resumen_una_frase": resumen,
        "enunciado_narration_es": f"Día {day}. {title}. {resumen}",
        "libro_dia": {
            "left_page": "vacía (el texto se superpone: enunciado + resumen_una_frase)",
            "right_page_image_prompt": cfg["book_image_prompt"],
            "right_page_video_prompt": cfg["book_video_prompt"],
        },
        "consideracion_source": f"days/consideraciones_tradicionales.json#dias.{day}",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--day", type=int, required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    day = args.day
    cfg = DAY_CONFIG[day]

    traditional = load(ROOT / "days" / "consideraciones_tradicionales.json")["dias"]
    cons, title = traditional[str(day)], traditional[str(day)]["titulo"]
    next_title = traditional[str(day + 1)]["titulo"] if day < 9 else ""
    missions = load(ROOT / "assets" / "common" / "misiones_del_dia.json")["by_day"][str(day)]
    churches = load(ROOT / "assets" / "common" / "churches.json")
    church_id = churches["day_rotation_consideracion"][str(day)]
    church = next(c for c in churches["churches"] if c["id"] == church_id)

    s4_story = load(ROOT / "assets" / "storyboard" / "s4" / "story.json")
    durations = {s["id"]: s["end_s"] - s["start_s"] for s in s4_story["shots"]}

    day_path = ROOT / "days" / f"day_{day:02d}.json"
    day_json = build_day_json(day, title, cfg, cons, church, load(day_path))
    variants = {
        "s4": build_s4_variant(day, title, cfg, cons, durations),
        "s8": build_s8_variant(day, missions),
        "s9": build_s9_variant(day, next_title),
    }

    if args.dry_run:
        print(json.dumps({"day": day_json["enunciado"], "s4": variants["s4"]}, ensure_ascii=False, indent=1)[:6000])
        return 0

    dump(day_path, day_json)
    for section, variant in variants.items():
        story_path = ROOT / "assets" / "storyboard" / section / "story.json"
        story = load(story_path)
        story.setdefault("day_variants", {})[str(day)] = variant
        dump(story_path, story)
        print("updated", story_path.relative_to(ROOT))
    print("updated", day_path.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
