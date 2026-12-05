"""Shot spec -> prompt for the proven image recipe (round-3 S5b + in-flat plates).

All proven text blocks are imported from tools/bakeoff.py and tools/in_flat_test.py; this module
only adds per-camera sentences, plate roles, the outside-location block and spec validation.
Block order matches in_flat_test.prompt_for: identity, face/hair anchors, room (or setting),
scene, proportions, body, home (or outside), no-instruments, de-glam, phone feel.
Optional `props` (belonging ids, tools/demi_gen/props.py) add a belongings block after the room
(or setting) block and their reference images after the plates; without props the prompt is
unchanged.
"""
from __future__ import annotations

import re
import time
from pathlib import Path

from demi_gen import common  # noqa: F401  (puts tools/ on sys.path)
from demi_gen import props as props_mod  # noqa: E402
from bakeoff import (R2_ENDPOINTS, R2_GPT_IDENTITY_3, R2_GPT_PHONE, R3_DEGLAM,  # noqa: E402
                     R3_HOME, R3_NO_INSTRUMENTS)
from in_flat_test import (BODY, FIXED, NIGHT_STUDIO, PLATES, PROPORTIONS,  # noqa: E402
                          SHOTS, anchors_block, est_cost, identity_block, room_block)

ROOT = common.ROOT
EP = R2_ENDPOINTS["gpt25"]  # openai/gpt-image-2.5/sunburst/edit, 1536x2048, high, png

# Identity refs, in this order = images 1, 2, 3 (same files round 3 / in_flat_test uploaded).
FACE_REF_FILES = [
    ("portrait", ROOT / "assets" / "photos" / "demi lena.JPG"),
    ("snap_a", ROOT / "assets" / "generated" / "bakeoff" / "round2" / "refs" / "snap_a_crop.png"),
    ("snap_d", ROOT / "assets" / "generated" / "bakeoff" / "round2" / "refs" / "snap_d_crop.png"),
]

# Canon (2026-12-03): Demi lives alone. Every shot must be physically possible for her to take
# herself, so there is no third-person camera.
CAMERAS = ("front-selfie", "mirror-selfie", "propped", "pov", "rear-handheld", "none")
REMOVED_CAMERAS = {"third-person-candid": "Demi lives alone; use propped/timer",
                   "third-person": "Demi lives alone; use propped/timer"}
# Cameras where her face is never in frame (face_visible forced to false).
NO_FACE_CAMERAS = ("pov", "rear-handheld", "none")
# Cameras with no person at all: no face refs are sent, plates become images 1..n.
NO_PERSON_CAMERAS = ("rear-handheld", "none")

# Bathroom is not in in_flat_test.FIXED; this is the README "Fixed" list, word for word
# (frame-left/right references dropped, as FIXED does for the other rooms).
FIXED_ROOMS = dict(FIXED)
FIXED_ROOMS["bathroom"] = (
    "A white bath along the west wall, with a chrome shower and a single clear glass screen. "
    "White metro tiles in a brick pattern, full height around the bath. A small frosted sash "
    "window above the bath (no view). A wall-hung basin with a chrome tap and a white "
    "single-door mirror cabinet above it, on the south wall. A white toilet and a chrome ladder "
    "towel rail on the north wall. Large white tiles to half height elsewhere, and pale grey "
    "floor tiles."
)

ROOM_NAMES = {
    "living": "living room",
    "studio": SHOTS["s2_studio_night"]["room_name"],  # "...spare second bedroom ... NO bed ..."
    "bedroom": "bedroom",
    "kitchen": "kitchen",
    "hallway": "hallway",
    "bathroom": "bathroom",
}

# What each approved plate shows (from assets/locations/flat/README.md "which plate" tables).
PLATE_INFO = {
    "living_01_dining-sofa-window": "the wide master view: dining table (long side facing the sofa, four black chairs), sofa, window A",
    "living_02_window-desk-sofa": "window B, the AI-engineering desk and whiteboard, the sofa corner",
    "living_03_sofa-view": "the view FROM the sofa: desk, door, sideboard",
    "living_05_window-corner": "the sofa wall: the sofa, the black frames above and leaning on it, the palm, the window with sheers",
    "bedroom_01_wardrobe-mirror": "the master view: mirrored wardrobe, bed, pendant, bedside table",
    "bedroom_02_window-wall": "the east window wall with the roller blind, morning light",
    "bedroom_03_mirror-front": "the mirrored wardrobe straight on; the mirror reflects the bed, bedside table and window",
    "bedroom_04_pillow-selfie": "the bed head and pillows against the plain north wall (in-bed selfie background)",
    "studio_01_doorway": "the master view from the door: desk along the left wall, window ahead",
    "studio_02_desk-side": "the desk from near the door (side-view camera position), the bare wall above it with the taped postcard, and the window",
    "studio_03_chair-selfie": "the corner behind the desk chair: window with sheer and radiator, folded clothes airer and cardboard boxes, bare white wall, low white shelf",
    "studio_04_desk-pov": "close-up of the desk gear: speakers on foam pads, laptop on a stand, audio interface, 4x4 pad controller, anglepoise lamp",
    "kitchen_01_doorway": "the master view of the whole galley from the door",
    "kitchen_02_reverse-to-door": "the galley looking back towards the door (background for a selfie with her back to the window)",
    "kitchen_03_counter": "the counter corner by the window: hob, sage cabinets, tiles, kettle, utensil jar, sink, sash window",
    "bathroom_01_doorway": "the master view from the door: bath, basin and mirror cabinet, toilet",
    "bathroom_02_mirror-cabinet": "the basin and mirror cabinet straight on (mirror selfie)",
    "bathroom_03_reverse-to-door": "the bathroom looking back towards the door",
    "hallway_01_to-front-door": "the master view down the hall to the front door",
    "hallway_02_to-living-room": "the hall looking south to the living room, with the round mirror",
    "hallway_03_hooks-bike": "the north end: coat hooks, shoe rack, front door, the green bike",
}

DEFAULT_ROLES = [
    "PRIMARY reference: the background and the camera viewpoint of this shot.",
    "SECONDARY reference: the same room from another angle, for layout, colours and object details.",
    "SECONDARY reference: the same room from another angle, for layout, colours and object details.",
]

HAIR_PRESETS = {
    "plaits": "auburn/copper hair in two loose plaits with flyaway strands",
    "loose": SHOTS["s3_bedroom_mirror"]["hair"],
    "ponytail": "auburn/copper hair pulled back in a loose low ponytail with flyaway strands",
}
DEFAULTS = {
    "hair": HAIR_PRESETS["plaits"],
    "clothing": "an oversized plain black hoodie",
    "expression": "a neutral, slightly tired, candid expression, mouth relaxed and closed",
    "face_visible": True,
}

CAMERA_TEXT = {
    "front-selfie": (
        "Front-camera iPhone selfie held at arm's length in her RIGHT hand. The selfie is saved "
        "unmirrored, so her phone arm appears on the LEFT side of the image, partly in frame. "
        "The phone is held at her eye level, straight on, not above her; her eyes are on the "
        "phone screen just below the lens. Slight wide-angle front-camera distortion. Exactly "
        "two hands in total: one holds the phone, and anything else she holds (a mug, a cup) is "
        "in her LEFT hand."
    ),
    "mirror-selfie": (
        "Mirror selfie: we see her reflection. The phone is in her RIGHT hand and appears on the "
        "RIGHT side of the image. The phone is in a thick, plain matte black silicone case whose "
        "raised back hides the camera module: only ONE small round lens opening is visible in a "
        "corner, no multi-lens camera island, no logo, nothing that resembles a real phone model. "
        "The mirror shows a consistent reverse view of the room. Slightly awkward, unposed "
        "stance, weight on one leg. Faint smudges on the mirror."
    ),
    "propped": (
        "She set this up herself: her phone is propped on a shelf, the desk, a windowsill or a "
        "small tripod, shooting on its timer or recording. A fixed, slightly awkward camera "
        "position: a bit too low or a bit too high, slightly tilted, part of the room and maybe "
        "part of her cut off at the frame edge, the off-centre framing of a phone timer shot. "
        "She is busy with what she is doing and not looking at the camera. Her RIGHT hand does "
        "the dominant task (trackpad, knobs, mug, pen). No stride, no fashion or editorial pose, "
        "no eye contact with the lens."
    ),
    "pov": (
        "First-person point of view from her own eyes, shot on her iPhone held in her RIGHT "
        "hand or close to her chest: we see only her hands and forearms (sleeves of her clothes) "
        "and what is in front of her, never her face. Exactly two hands at most; she is "
        "right-handed, so her right hand does the dominant task unless it holds the phone."
    ),
    "rear-handheld": (
        "Shot on the iPhone rear camera held in her RIGHT hand, pointing at the objects or the "
        "view in front of her, not at herself. She is behind the camera: no face and no body in "
        "frame, at most her own LEFT hand or forearm entering from the edge. Slightly crooked "
        "framing, imperfect focus, not centred."
    ),
    "none": (
        "No person in the frame at all: an iPhone photo of the place and objects only, as if she "
        "just took it and stepped away. Slightly crooked, casual framing, imperfect focus."
    ),
}

# Canon 2026-12-05: her one recurring hand detail (quiet signature, never the subject).
NAILS_TEXT = ("Her fingernails are short with black nail polish that is a few days old and "
              "slightly chipped at the tips; it is a small natural detail, not a manicure.")

ALONE_TEXT = (
    "She lives alone: she is the only person in the image. Nobody else is in the flat: no second "
    "person, no other hands, no one else's reflection, no one in a doorway."
)

FACE_TEXT = {
    True: "Her face is clearly visible and recognisable: eyes open, not covered.",
    "partial": ("Her face is only partly visible (turned away, in profile, or partly hidden by "
                "the phone or her hand); what is visible matches images 1-3."),
    False: ("Her face is not visible in this photo (turned away, cropped out or hidden); she is "
            "recognisable only by her hair, build and clothing."),
}

# README light states (night is the one that needs relighting from daylight plates).
NIGHT_TEXT = {
    "studio": NIGHT_STUDIO,
    "living": ("It is night: the reference photos are daylight, but relight the same room for "
               "night. The mushroom lamp on the sideboard plus the globe string lights give warm "
               "pools; the laptop screen glow is the only cool light. Both windows are dark with "
               "faint street-lamp orange at window A. iPhone night-mode noise."),
    "bedroom": ("It is night: the reference photos are daylight, but relight the same room for "
                "night. The bedside cage-bulb lamp is warm and low; phone-screen glow on her face "
                "for in-bed shots. The window is dark. iPhone night-mode noise."),
    "kitchen": ("It is night: the reference photos are daylight, but relight the same room for "
                "night. A warm overhead ceiling light; the window is black with reflections. "
                "iPhone night-mode noise."),
    "hallway": ("It is night: the reference photos are daylight, but relight the same hall for "
                "night. Warm ceiling downlights; doors mostly closed. iPhone night-mode noise."),
    "bathroom": ("It is night: the reference photos are daylight, but relight the same room for "
                 "night. A cool-white ceiling light with harsher shadows; the frosted glass is "
                 "dark. iPhone night-mode noise."),
}

SEASON_BY_MONTH = {12: "winter", 1: "winter", 2: "winter", 3: "spring", 4: "spring", 5: "spring",
                   6: "summer", 7: "summer", 8: "summer", 9: "autumn", 10: "autumn", 11: "autumn"}
SEASON_TEXT = {
    "winter": "London in winter: bare or nearly bare trees, low grey light, people in coats",
    "spring": "London in spring: fresh green leaves, changeable light",
    "summer": "London in summer: full green trees, warm light",
    "autumn": "London in autumn: yellowing leaves, soft low light",
}

OUTSIDE_CANON = (
    "Location canon: she lives in Peckham, South London, near Peckham Rye park; this is an "
    "ordinary outdoor spot in her area. Nothing in the image identifies an exact place: no "
    "landmarks, no street signs, no house numbers, no shop names, no bus numbers or route signs, "
    "no legible text, brand names, logos or recognisable real products anywhere. Any other people "
    "are few, small and in the background, with no clearly visible or identifiable faces (backs "
    "turned, distant or out of focus)."
)


class SpecError(ValueError):
    pass


def _resolve_plate(room: str, p) -> tuple[str, str | None]:
    """Plate entry -> (path relative to plates/, explicit role or None)."""
    role = None
    if isinstance(p, dict):
        role = p.get("role")
        p = p.get("file") or p.get("plate")
    if not isinstance(p, str) or not p:
        raise SpecError(f"bad plate entry {p!r}")
    if "/" not in p:
        p = f"{room}/{p}"
    if not p.endswith(".png"):
        p += ".png"
    if not (PLATES / p).exists():
        raise SpecError(f"plate not found: assets/locations/flat/plates/{p}")
    return p, role


def normalise(spec: dict) -> dict:
    """Validate the spec and fill canon defaults. Returns a new dict."""
    s = dict(spec)
    cam = s.get("camera")
    if cam in REMOVED_CAMERAS:
        raise SpecError(REMOVED_CAMERAS[cam])
    if cam not in CAMERAS:
        raise SpecError(f"camera must be one of {CAMERAS}, got {cam!r}")
    if not s.get("scene"):
        raise SpecError("scene (free text) is required")
    fv = s.get("face_visible", DEFAULTS["face_visible"])
    if fv not in (True, False, "partial"):
        raise SpecError("face_visible must be true, false or \"partial\"")
    if cam in NO_FACE_CAMERAS:
        if "face_visible" in spec and spec["face_visible"] is not False:
            raise SpecError(f"camera {cam!r} never shows her face; set face_visible false")
        fv = False
    s["face_visible"] = fv
    hair = s.get("hair") or DEFAULTS["hair"]
    hair = HAIR_PRESETS.get(hair, hair)
    if "auburn" not in hair.lower() and "copper" not in hair.lower():
        hair = "auburn/copper hair, " + hair
    s["hair"] = hair
    s["clothing"] = s.get("clothing") or DEFAULTS["clothing"]
    s["expression"] = s.get("expression") or DEFAULTS["expression"]
    anchors = s.get("anchors") or []
    if isinstance(anchors, str):
        anchors = [anchors]
    s["anchors"] = anchors

    if s.get("location") == "outside":
        if s.get("room") or s.get("plates"):
            raise SpecError("location \"outside\" takes a free-text setting, not room/plates")
        if not s.get("setting"):
            raise SpecError("location \"outside\" needs a free-text setting")
        if cam in NO_PERSON_CAMERAS:
            raise SpecError(f"camera {cam!r} outside has no reference images at all (no face "
                            "refs, no plates); not supported by this recipe")
        s["plates_resolved"] = []
    else:
        room = s.get("room")
        if room not in FIXED_ROOMS:
            raise SpecError(f"room must be one of {sorted(FIXED_ROOMS)} (or location: outside)")
        plates = s.get("plates") or []
        if not 1 <= len(plates) <= 3:
            raise SpecError("flat shots need 1-3 room plates (README rule 2); see the "
                            "'which plate for which shot' table in assets/locations/flat/README.md")
        s["plates_resolved"] = [_resolve_plate(room, p) for p in plates]

    # Optional recurring belongings (assets/belongings/): refs go after the face refs and plates.
    s["props_resolved"] = props_mod.resolve(spec["props"], SpecError) if spec.get("props") else []
    base = (0 if cam in NO_PERSON_CAMERAS else len(FACE_REF_FILES)) + len(s["plates_resolved"])
    limit = common.MAX_REFS.get(EP["endpoint"], common.DEFAULT_MAX_REFS)
    s["prop_refs"] = props_mod.fit_refs(s["props_resolved"], base, limit)
    return s


def _plate_role(i: int, rel_path: str, explicit: str | None) -> str:
    stem = Path(rel_path).stem
    role = explicit or DEFAULT_ROLES[i]
    info = PLATE_INFO.get(stem)
    return f"{role} It shows {info}." if info and not explicit else role


def _scene_block(s: dict) -> str:
    cam = s["camera"]
    parts = [CAMERA_TEXT[cam], s["scene"].strip()]
    if cam not in NO_PERSON_CAMERAS:
        parts.append(f"She wears {s['clothing']}.")
        parts.append(NAILS_TEXT)
        if cam != "pov":
            parts += [f"Expression: {s['expression']}.", FACE_TEXT[s["face_visible"]]]
    if s.get("location") != "outside":
        parts.append(ALONE_TEXT if cam not in NO_PERSON_CAMERAS else
                     "Nobody is in the frame: no person, no hands except as stated above, no one "
                     "in a mirror or doorway.")
    light = s.get("light")
    if light:
        if light == "night" and s.get("room") in NIGHT_TEXT:
            parts.append(NIGHT_TEXT[s["room"]])
        else:
            parts.append(f"Light: {light}.")
    return " ".join(parts)


_IMG_IDS = re.compile(r"([Ii]mages? )(\d(?:, \d)*)")


def _renumber_from_1(text: str, n_face_refs: int = 3) -> str:
    """room_block numbers plates from image 4 (after the 3 face refs). With no face refs sent,
    shift every 'image(s) N' reference down so plates are images 1..n."""
    return _IMG_IDS.sub(lambda m: m.group(1) + ", ".join(
        str(int(d) - n_face_refs) for d in m.group(2).split(", ")), text)


_PUT_HER = "Put her into exactly this room"
_LAPTOP_CUE = " A 13-14 inch"
_BODY_REL = " relative to her body"
assert _LAPTOP_CUE in PROPORTIONS and _BODY_REL in PROPORTIONS.split(_LAPTOP_CUE)[0]

POV_IDENTITY = ("Her face is not in this photo. Use images 1-3 only for her fair skin tone and "
                "her hands; do not show her face.")


def _wants_proportions(s: dict) -> bool:
    # The laptop/phone scale cue goes into every flat shot. Outside it is only added when a
    # laptop is mentioned, so the word "laptop" doesn't invite one into a park photo.
    if s.get("location") != "outside":
        return True
    text = " ".join([s["scene"], " ".join(s["anchors"]), s.get("setting", "")]).lower()
    return "laptop" in text


def build_prompt(spec: dict) -> tuple[str, dict]:
    """Returns (prompt, normalised spec)."""
    s = normalise(spec)
    cam = s["camera"]
    person = cam not in NO_PERSON_CAMERAS
    shot = {"hair": s["hair"], "tired": bool(s.get("tired"))}
    face_blocks = [anchors_block(shot)] if cam != "pov" else [POV_IDENTITY]
    blocks = []
    if s.get("location") == "outside":
        season = s.get("season") or SEASON_BY_MONTH[int(time.strftime("%m"))]
        must = (f" These must be visible: {', '.join(s['anchors'])}." if s["anchors"] else "")
        blocks += [R2_GPT_IDENTITY_3, *face_blocks,
                   f"SETTING (outdoors, no room references): {s['setting'].strip()}. "
                   f"{SEASON_TEXT.get(season, season)}.{must}"]
    else:
        plates = s["plates_resolved"]
        room_shot = {
            "plates": [p for p, _ in plates],
            "plate_roles": [_plate_role(i, p, r) for i, (p, r) in enumerate(plates)],
            "room_name": s.get("room_name") or ROOM_NAMES[s["room"]],
            "room_fixed": FIXED_ROOMS[s["room"]],
            "anchors": ", ".join(s["anchors"]) if s["anchors"] else
            "the room's fixed furniture as in the references",
        }
        if person:
            blocks += [identity_block(len(plates)), *face_blocks, room_block(room_shot)]
        else:  # no face refs sent: plates are images 1..n, and nobody is put into the room
            rb = _renumber_from_1(room_block(room_shot))
            assert _PUT_HER in rb and re.search(r"[Ii]mages? 1\b", rb), "room_block text changed"
            rb = rb.replace(_PUT_HER, "Show exactly this room")
            blocks.append(rb)
    if s["props_resolved"]:
        first = len(face_ref_files(s)) + len(s["plates_resolved"]) + 1
        blocks.append(props_mod.props_block(s["props_resolved"], s["prop_refs"], first))
    blocks.append(_scene_block(s))
    if _wants_proportions(s):
        blocks.append(PROPORTIONS if person else
                      PROPORTIONS.split(_LAPTOP_CUE)[0].replace(_BODY_REL, ""))
    if person:
        blocks.append(BODY)
    blocks.append(OUTSIDE_CANON if s.get("location") == "outside" else R3_HOME)
    blocks.append(R3_NO_INSTRUMENTS)
    if person:
        blocks.append(R3_DEGLAM)
    blocks.append(R2_GPT_PHONE)
    return "\n\n".join(blocks), s


def face_ref_files(s: dict) -> list:
    return [] if s["camera"] in NO_PERSON_CAMERAS else FACE_REF_FILES


def image_count(s: dict) -> int:
    return len(face_ref_files(s)) + len(s["plates_resolved"]) + len(s.get("prop_refs", []))


def cost_per_image(s: dict) -> float:
    return est_cost(image_count(s))
