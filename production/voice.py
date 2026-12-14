"""Build the timed English master and study audio. KOKORO_DIR contains Kokoro v1 weights."""

from pathlib import Path
import os
import json
import numpy as np
import soundfile as sf
import subprocess
import imageio_ffmpeg
import hashlib
from kokoro_onnx import Kokoro

os.chdir(Path(__file__).resolve().parent)
Path("cache").mkdir(exist_ok=True)
model = Path(os.environ["KOKORO_DIR"])
k = Kokoro(str(model / "kokoro-v1.0.onnx"), str(model / "voices-v1.0.bin"))
voice = "af_heart"
assert voice in k.get_voices()
scenes = [
    [
        "DNA versus RNA",
        "Nucleic acids",
        [
            "How can a muscle cell make an enzyme while its gene stays inside the nucleus?",
            "Two related molecules share the work. DNA stores the instructions, and RNA helps the cell use them.",
            "Look closely at their building blocks. A difference of just one oxygen atom will help you tell their sugars apart.",
        ],
    ],
    [
        "Inside a nucleotide",
        "Shared building blocks",
        [
            "Both nucleic acids are chains of smaller units called nucleotides.",
            "Each unit has three parts. Find the phosphate group, the five-carbon sugar, and the nitrogenous base.",
            "The sugar connects to the base on one side and to phosphate on the other.",
            "The order of the bases along a strand carries information.",
        ],
    ],
    [
        "One oxygen apart",
        "The sugars",
        [
            "The sugar in DNA is deoxyribose. The sugar in RNA is ribose.",
            "Look at the carbon marked two prime on each sugar.",
            "In DNA, a hydrogen occupies the position where RNA has a hydroxyl group, one oxygen bonded to hydrogen.",
            "That extra oxygen makes the RNA backbone more vulnerable to chemical breakdown under alkaline conditions.",
        ],
    ],
    [
        "Which bases pair?",
        "Hydrogen bonds",
        [
            "Adenine and guanine have two rings. These bases are purines.",
            "Cytosine, thymine and uracil each have one ring. They are pyrimidines.",
            "In DNA, adenine pairs with thymine through two hydrogen bonds. Guanine pairs with cytosine through three.",
            "In RNA, uracil takes the place of thymine and can pair with adenine.",
        ],
    ],
    [
        "The double helix",
        "DNA structure",
        [
            "Follow the outside of the DNA molecule. Sugars alternate with phosphates along each backbone.",
            "Strong covalent bonds link the units within a strand. Hydrogen bonds connect complementary bases across the gap.",
            "One strand runs from five prime to three prime. Its partner runs in the opposite direction. We call this antiparallel.",
            "The paired strands twist around a common axis, forming a double helix.",
        ],
    ],
    [
        "A strand that folds",
        "RNA structure",
        [
            "Most cellular RNA begins as a single strand. Does that mean it stays straight?",
            "Watch what happens when two complementary regions of the same strand meet.",
            "Bases pair to make a short double-stranded stem. The unpaired section at the turn forms a loop.",
            "Several such interactions help transfer RNA fold into a compact shape that fits the ribosome.",
        ],
    ],
    [
        "DNA meets RNA",
        "Transcription",
        [
            "In the nucleus, RNA polymerase opens a short section of DNA and reads one strand as its template.",
            "For a template that reads T, A, C, the complementary RNA reads A, U, G.",
            "For a moment, the new RNA pairs directly with the DNA template inside the enzyme.",
            "As the RNA peels away, the DNA strands pair up again. The RNA copy grows from five prime to three prime.",
        ],
    ],
    [
        "Three jobs for RNA",
        "Protein synthesis",
        [
            "After processing, messenger RNA can leave the nucleus and carry the instructions to a ribosome.",
            "Transfer RNA matches its anticodon to a codon on the message and brings the corresponding amino acid.",
            "Ribosomal RNA helps form the peptide bonds that join amino acids into a chain.",
            "That chain can fold into a working enzyme. The cell has used the information while keeping its gene in the nucleus.",
        ],
    ],
]
experiments = [
    "Look at the two prime carbon. A hydroxyl group there points to ribose. A strand built from ribose and containing uracil fits the usual pattern for RNA.",
    "The two strands can separate locally while their sugar and phosphate backbones remain intact. This gives an enzyme access to the sequence of bases on a DNA template.",
    "A single RNA strand can double back on itself. Complementary bases can then pair within the same molecule to form a stem, leaving a loop at the turn.",
]


def speak(s):
    for a, b in [
        ("DNA", "D N A"),
        ("RNA", "R N A"),
        ("A, U, G", "ay, you, gee"),
        ("T, A, C", "tee, ay, see"),
    ]:
        s = s.replace(a, b)
    file = Path("cache/" + hashlib.sha256((voice + s).encode()).hexdigest()[:14] + ".wav")
    if not file.exists():
        x, sr = k.create(s, voice=voice, lang="en-us", speed=1.02)
        assert sr == 24000
        x = x / max(0.01, np.max(abs(x))) * 0.83
        sf.write(file, x, sr)
    return sf.read(file, dtype="float32")[0]


def stamp(t):
    ms = round(t * 1000)
    return f"00:{ms // 60000:02}:{ms // 1000 % 60:02}.{ms % 1000:03}"


parts = []
cues = []
chapters = []
n = 0


def add(x):
    global n
    parts.append(x)
    n += len(x)


def delay(t):
    add(np.zeros(int(24000 * t), np.float32))


for i, (title, loc, lines) in enumerate(scenes):
    chapter = dict(title=title, loc=loc, start=n / 24000, lines=[])
    delay(0.65 if i else 1)
    for s in lines:
        start = n / 24000
        x = speak(s)
        add(x)
        end = n / 24000
        print(round(start, 2), round(end - start, 1), s, flush=True)
        chapter["lines"].append([start, end, s])
        import textwrap

        chunks = textwrap.wrap(s, 39, break_long_words=False)
        if len(chunks) > 2:
            j = min(range(1, len(s)), key=lambda j: abs(j - len(s) / 2) if s[j] == " " else 999)
            chunks = [s[:j], s[j + 1 :]]
        else:
            chunks = [s]
        t = start
        for ix, a in enumerate(chunks):
            stop = end + 0.14 if ix == len(chunks) - 1 else start + (end - start) * len(a) / len(s)
            if len(a) > 41:
                mid = min([j for j, c in enumerate(a) if c == " "], key=lambda j: abs(j - len(a) / 2))
                a = a[:mid] + "\n" + a[mid + 1 :]
            cues.append(f"{stamp(t)} --> {stamp(stop)}\n" + a)
            t = stop
        delay(0.38)
    delay(0.52)
    chapter["end"] = n / 24000
    chapters.append(chapter)
delay(4)
sf.write("cache/voice.wav", np.concatenate(parts), 24000)
Path("cache/scenes.json").write_text(json.dumps(chapters, indent=2))
Path("../app/data.js").write_text(
    "const chapters=" + json.dumps(chapters) + ";\nconst cases=" + json.dumps(experiments) + ";\n"
)
Path("../app/media/English.vtt").write_text("WEBVTT\n\n" + "\n\n".join(cues) + "\n", encoding="utf8")
for i, s in enumerate(experiments):
    x = np.concatenate([np.r_[speak(a + "."), np.zeros(9000)] for a in s[:-1].split(". ")])
    sf.write(f"cache/case{i}.wav", x, 24000)
    subprocess.run(
        [
            imageio_ffmpeg.get_ffmpeg_exe(),
            "-loglevel",
            "error",
            "-y",
            "-i",
            f"cache/case{i}.wav",
            f"../app/media/case{i}.mp3",
        ],
        check=True,
    )
