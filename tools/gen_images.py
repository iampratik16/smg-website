"""Generate the atmospheric imagery for the SMG site via Vertex AI.
ponytail: flat manifest + thread pool, no CLI, no config file. Re-run regenerates all.
"""
import concurrent.futures as cf, pathlib, sys
from google import genai
from google.genai import types

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets/img/gen"
OUT.mkdir(parents=True, exist_ok=True)
MODEL = "gemini-3-pro-image"

# One shared client: a per-call temporary gets collected mid-request and the
# transport closes under the thread pool.
# project comes from GOOGLE_CLOUD_PROJECT, credentials from
# GOOGLE_APPLICATION_CREDENTIALS — both set in the environment, so neither the
# project id nor a key path is hard-coded in a file that ships in a public repo
CLIENT = genai.Client(vertexai=True, location="global")

# Shared art direction. Keeps every plate in one visual world.
LOOK = (
    "Shot on 35mm film, heavy organic grain, deep crushed blacks, a single hard raking "
    "light source, desaturated almost-monochrome with a faint warm oxblood cast. "
    "Editorial, restrained, expensive. Absolutely no text, no lettering, no numbers, "
    "no logos, no watermarks, no captions. No recognisable human faces."
)

# The hero plate is clipped inside letterforms, so the shared LOOK's crushed
# blacks would erase the headline. It gets its own, inverted direction.
# The two generated plates that sit on release cards. They are album artwork in
# the layout, next to real sleeves, so they have to hold colour the way a sleeve
# does: the shared LOOK's desaturation would make them read as the odd ones out.
COLOUR = (
    "Shot on 35mm colour film, heavy organic grain, rich saturated colour: deep "
    "magenta and crimson stage light raking across the subject, warm amber and gold "
    "highlights, a cool teal shadow side. Editorial, expensive, high local contrast. "
    "Absolutely no text, no lettering, no numbers, no logos, no watermarks, no "
    "captions. No recognisable human faces."
)

LOOKS = {"dhol": COLOUR, "tape": COLOUR, "crate": COLOUR, "hero": (
    "Shot on 35mm film, heavy organic grain, near-monochrome with a faint warm oxblood "
    "cast. High key: bright luminous highlights across the whole frame, no large empty "
    "black areas. Editorial, restrained, expensive. Absolutely no text, no lettering, "
    "no numbers, no logos, no watermarks, no captions. No recognisable human faces."
)}

PLATES = {
    "studio": ("16:9",
        "An analogue mixing desk in a dark London studio at 3am, extreme shallow depth of "
        "field across a row of worn channel faders, dust suspended in a shaft of light from "
        "a doorway, everything else falling into black."),
    "city": ("21:9",
        "A wet empty London side street at night seen from pavement level, rain standing in "
        "the tarmac, a single sodium streetlamp smeared across the water, terraced brick "
        "receding into fog."),
    "dhol": ("16:9",
        "Extreme macro of a traditional dhol drum: the taut goatskin head meeting a dark "
        "lacquered mango-wood shell, thick jute rope tensioning pulled across the frame, "
        "the skin scuffed and worn from years of playing."),
    "lacquer": ("4:5",
        "Extreme macro of a vinyl record lacquer being cut, the cutting stylus throwing a "
        "fine continuous ribbon of swarf, concentric grooves catching the light like water."),
    "rig": ("16:9",
        "Looking straight up into a club lighting rig from the middle of the floor, dense "
        "haze, hard beams cutting through smoke, scaffolding and cable silhouetted, no people."),
    "crowd": ("21:9",
        "A dense crowd in a dark basement club photographed from behind and above as pure "
        "silhouette, hands raised, lit only by backlight through heavy smoke, faces unreadable."),
    "tape": ("1:1",
        "Extreme macro of a reel of quarter-inch analogue tape, the oxide surface catching "
        "raking light, splice marks visible, the reel edge falling out of focus."),
    "concrete": ("21:9",
        "A vast raw board-marked concrete wall lit by hard low sun from one side, every "
        "timber grain and tie-hole in sharp relief, upper half in total shadow."),
    # Hero plate. Read INSIDE the letterforms of "SUPREME", so unlike every other
    # plate it must be bright edge to edge: a crushed-black image clipped to text
    # is an invisible headline. Luminous, not dark.
    "hero": ("21:9",
        "Looking up into a club lighting rig through dense haze: hard white beams of light "
        "fanning out and crossing the entire frame edge to edge, bright and luminous, "
        "volumetric smoke catching every beam, scaffolding and cable in silhouette, "
        "a row of raised hands as black silhouette along the very bottom edge. "
        "High key, bright highlights filling the frame, strong local contrast."),

    # Sits on the release wall as the open call for new artists, so it takes
    # the colour direction like the other two cards there.
    "crate": ("4:5",
        "Looking down into a record shop crate packed with vinyl sleeves, a pair of "
        "hands mid-flip through them, the sleeves a dense wall of colour, shop light "
        "raking across the top edges of the records."),

    "og": ("16:9",
        "A dark lacquered mango-wood surface with a taut drum skin at one edge and the faint "
        "curve of a vinyl record at the other, lit by one hard raking light, mostly empty black."),
}


def one(name, spec):
    ratio, subject = spec
    try:
        r = CLIENT.models.generate_content(
            model=MODEL,
            contents=f"{subject}\n\n{LOOKS.get(name, LOOK)}",
            config=types.GenerateContentConfig(
                response_modalities=["IMAGE"],
                image_config=types.ImageConfig(aspect_ratio=ratio),
            ),
        )
        for p in r.candidates[0].content.parts:
            if getattr(p, "inline_data", None) and p.inline_data.data:
                dest = OUT / f"{name}.png"
                dest.write_bytes(p.inline_data.data)
                return f"ok   {name:9s} {ratio:5s} {len(p.inline_data.data)//1024}KB"
        return f"EMPTY {name} (no image part returned)"
    except Exception as e:
        return f"FAIL {name}: {type(e).__name__}: {str(e)[:160]}"


if __name__ == "__main__":
    want = sys.argv[1:] or list(PLATES)
    with cf.ThreadPoolExecutor(max_workers=5) as ex:
        for line in ex.map(lambda n: one(n, PLATES[n]), want):
            print(line, flush=True)
