"use strict";
const $ = (id) => document.getElementById(id);
const video = $("film"),
  sound = $("listen"),
  experiment = $("explain");
let player = video,
  current = -1,
  shortcuts = true;
try {
  shortcuts = localStorage.getItem("dna-versus-rna-keys") !== "off";
} catch {}
// Browsers commonly block external caption requests under file://.
if (location.protocol === "file:" && typeof VTTCue === "function") {
  const track = video.querySelector("track");
  track.remove();
  const local = video.addTextTrack("captions", "English", "en");
  local.mode = "hidden";
  for (const ch of chapters)
    for (const [start, end, text] of ch.lines)
      local.addCue(new VTTCue(start, end + 0.14, text));
}
const slides = [
  "cover",
  "unit",
  "sugars",
  "pairs",
  "helix",
  "loop",
  "copy",
  "roles",
];
const descriptions = [
  "A blue and green double helix turns beside a single gold RNA strand. Both have bases pointing inward.",
  "A phosphate group on the left and a two-ring base on the right join a five-carbon sugar in the middle. Together they form a nucleotide.",
  "The two sugars turn side by side. At the gold 2′ carbon, deoxyribose has a white hydrogen where ribose has a red oxygen bonded to a white hydrogen.",
  "Two-ring adenine and guanine each face a one-ring base. Two dotted rows join A to T and three join G to C. In RNA, A pairs with U.",
  "Sugars and phosphates alternate along two rails. The top strand runs 5′ to 3′ from left to right, the bottom runs 3′ to 5′. The ladder twists into a helix.",
  "A gold strand bends back on itself. The paired section forms a stem with a loop at one end. The next view shows a separate folded transfer RNA.",
  "A short section of DNA opens inside RNA polymerase. Template DNA 3′–TAC–5′ pairs with RNA 5′–AUG–3′. The gold RNA separates and DNA closes behind it.",
  "Gold messenger RNA runs between two ribosomal subunits. Transfer RNAs deliver amino acids. A chain of colored beads extends from the ribosome.",
];
const stamp = (t) =>
  String(Math.floor(t / 60)).padStart(2, "0") +
  ":" +
  String(Math.floor(t % 60)).padStart(2, "0");
const press = (el, b) => el.setAttribute("aria-pressed", String(b));
$("chapters").innerHTML = chapters
  .map(
    (ch, i) =>
      "<button><b>0" +
      (i + 1) +
      "</b><span>" +
      ch.title +
      "</span><time>" +
      stamp(ch.start) +
      "</time></button>",
  )
  .join("");
const buttons = [...$("chapters").children];
buttons.forEach(
  (b, i) => (b.onclick = () => jump(chapters[i].start + 0.46, !player.paused)),
);
function update() {
  const t = player.currentTime;
  const n = Math.max(
    0,
    chapters.findLastIndex((ch) => ch.start <= t),
  );
  const ch = chapters[n];
  if (n !== current) {
    buttons.forEach((b, i) => b.setAttribute("aria-current", String(i === n)));
    $("where").textContent = "0" + (n + 1) + "  /  " + ch.loc;
    const still = $("still").querySelector("img");
    still.src = "media/" + slides[n] + ".jpg";
    still.alt = descriptions[n];
    current = n;
  }
  const phrase = ch.lines.findLast((l) => l[0] <= t);
  $("words").textContent =
    t >= ch.end
      ? "Created by Dr. Victor Garcia Martinez, MSN-FNP, RN · Lone Star College-North Harris"
      : phrase?.[2] || descriptions[n];
  $("watch").textContent = player.ended
    ? "Replay journey"
    : player.paused
      ? "Play journey"
      : "Pause journey";
}
function toggle() {
  if (player.paused)
    player.play().catch(() => {
      $("words").textContent = "Use the media controls to start playback.";
    });
  else player.pause();
}
function jump(t, resume = false, focus = false) {
  experiment.pause();
  player.pause();
  player.currentTime = t;
  update();
  if (resume) toggle();
  if (focus) {
    $("journey").focus();
    $("journey").scrollIntoView({ block: "start" });
  }
}
function mode(reduce) {
  const next = reduce ? sound : video;
  if (next === player) return;
  player.pause();
  const t = player.currentTime;
  next.preload = "metadata";
  next.volume = player.volume;
  next.muted = player.muted;
  next.playbackRate = player.playbackRate;
  next.currentTime = t;
  player = next;
  video.hidden = reduce;
  $("still").hidden = !reduce;
  press($("motion"), reduce);
  $("cc").hidden = reduce;
  update();
}
$("watch").onclick = toggle;
$("motion").onclick = () => mode(player === video);
document.addEventListener("lsc-accessibility-change", (e) =>
  mode(e.detail.reduceMotion),
);
mode(window.LSCAccessibility?.prefersReducedMotion() || false);
for (const el of [sound, video]) {
  for (const ev of ["play", "timeupdate", "pause", "ended", "seeked"])
    el.addEventListener(ev, () => {
      if (el === player) update();
    });
  el.onplay = () => experiment.pause();
  el.onratechange = () => {
    if (el === player) {
      $("rate").value = el.playbackRate + "×";
      experiment.playbackRate = el.playbackRate;
    }
  };
  el.onvolumechange = () => {
    experiment.volume = el.volume;
    experiment.muted = el.muted;
  };
}
experiment.onplay = () => player.pause();
$("rate").onchange = () =>
  (player.defaultPlaybackRate = player.playbackRate =
    parseFloat($("rate").value));
function captions() {
  const track = video.textTracks[0];
  track.mode = track.mode === "showing" ? "disabled" : "showing";
  press($("cc"), track.mode === "showing");
}
$("cc").onclick = captions;
video.textTracks.onchange = () =>
  press($("cc"), video.textTracks[0].mode === "showing");
update();
function showDialog(script) {
  player.pause();
  experiment.pause();
  $("dialogtitle").textContent = script ? "Transcript" : "Keyboard shortcuts";
  $("inside").innerHTML = script
    ? '<a href="transcript.txt">Descriptive transcript</a>' +
      chapters
        .map(
          (ch, i) =>
            "<h3>" +
            ch.title +
            '</h3><p class="muted">' +
            descriptions[i] +
            "</p>" +
            ch.lines
              .map(
                ([t, end, s]) =>
                  '<button data-sec="' +
                  t +
                  '"><time>' +
                  stamp(t) +
                  "</time>" +
                  s +
                  "</button>",
              )
              .join(""),
        )
        .join("")
    : "<p><b>K</b> plays or pauses the journey.</p><p><b>J</b> goes back 10 seconds. <b>L</b> skips ahead 10 seconds.</p><p><b>C</b> toggles video captions.</p><p><b>T</b> opens the transcript. Select a line to hear it.</p><p><b>Alt + A</b> opens accessibility preferences.</p><p><b>Escape</b> closes a dialog.</p><p>These shortcuts are active outside media controls, form fields and dialogs.</p>";
  if (!script) {
    const label = document.createElement("label"),
      checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.checked = shortcuts;
    checkbox.onchange = () => {
      shortcuts = checkbox.checked;
      try {
        localStorage.setItem("dna-versus-rna-keys", shortcuts ? "on" : "off");
      } catch {}
    };
    label.append(checkbox, "Enable single-letter shortcuts");
    $("inside").prepend(label);
  }
  $("modal").showModal();
  $("modal").scrollTop = 0;
}
$("inside").onclick = (e) => {
  const b = e.target.closest("[data-sec]");
  if (b) {
    $("modal").close();
    jump(+b.dataset.sec, true, true);
  }
};
$("script").onclick = () => showDialog(true);
$("keys").onclick = () => showDialog(false);
$("close").onclick = () => $("modal").close();
document.addEventListener("keydown", (e) => {
  if (
    !shortcuts ||
    e.altKey ||
    e.ctrlKey ||
    e.metaKey ||
    document.querySelector("dialog[open]") ||
    e.target.closest("input,select,audio,video,textarea")
  )
    return;
  const key = e.key.toLowerCase();
  if (key === "k") toggle();
  if (key === "j" || key === "l")
    jump(
      Math.max(
        0,
        Math.min(
          player.duration || 200.04,
          player.currentTime + (key === "j" ? -10 : 10),
        ),
      ),
      !player.paused,
    );
  if (key === "c" && player === video) captions();
  if (key === "t") showDialog(true);
});
const features = [
  [
    "Phosphate",
    "unit",
    25,
    47,
    "Phosphate groups link the sugars of adjacent nucleotides in the backbone.",
    25.71,
  ],
  [
    "Sugar",
    "unit",
    46,
    48,
    "A five-carbon sugar connects the base to the backbone. Four carbons and an oxygen form the ring. The fifth carbon lies outside it.",
    32.23,
  ],
  [
    "2′ hydroxyl",
    "sugars",
    78,
    65,
    "This oxygen and hydrogen distinguish ribose from deoxyribose. The gold sphere marks the 2′ carbon.",
    49.58,
  ],
  [
    "Purine",
    "pairs",
    18,
    48,
    "Adenine has two fused rings, as does guanine. A purine pairs with a single-ring pyrimidine in standard base pairing.",
    66.59,
  ],
  [
    "Base pair",
    "pairs",
    73,
    48,
    "Three rows of dots represent the three hydrogen bonds in a guanine–cytosine pair. An adenine–thymine pair has two.",
    75.8,
  ],
  [
    "RNA loop",
    "loop",
    71,
    50,
    "This unpaired turn joins two complementary sections of the same RNA strand. The paired sections form the stem.",
    126.42,
  ],
  [
    "RNA polymerase",
    "copy",
    58,
    40,
    "The enzyme reads the DNA template strand and links complementary RNA nucleotides. For a short time DNA and RNA are paired.",
    140.3,
  ],
  [
    "Transfer RNA",
    "roles",
    52,
    47,
    "Transfer RNA matches a codon on messenger RNA and carries the corresponding amino acid to the ribosome.",
    174.65,
  ],
];
function selectFeature(i) {
  const [name, n, x, y, body] = features[i];
  $("anatomy").src = "media/" + n + ".jpg";
  $("anatomy").alt = "The ring marks " + name + ". " + body;
  $("pin").style.left = x + "%";
  $("pin").style.top = y + "%";
  $("structureText").innerHTML =
    "<h3>" + name + "</h3><p>" + body + "</p><button>Review the scene</button>";
  $("structureText").querySelector("button").onclick = () =>
    jump(features[i][5], true, true);
  [...$("structures").children].forEach((b, j) => press(b, i === j));
}
features.forEach(([name], i) => {
  const b = document.createElement("button");
  b.textContent = name;
  b.onclick = () => {
    player.pause();
    selectFeature(i);
  };
  $("structures").append(b);
});
selectFeature(0);
document.querySelectorAll("[data-view]").forEach(
  (b) =>
    (b.onclick = () => {
      player.pause();
      experiment.pause();
      document.querySelectorAll("[data-view]").forEach((a) => {
        press(a, a === b);
        $(a.dataset.view).hidden = a !== b;
      });
    }),
);
function condition() {
  player.pause();
  experiment.pause();
  const i = $("condition").selectedIndex;
  $("changed").textContent = $("condition").options[i].text;
  $("normal").textContent = [
    "Both nucleic acids contain a five-carbon sugar. Inspect the 2′ carbon.",
    "Hydrogen bonds hold opposite bases together. Covalent bonds hold each strand together.",
    "A single RNA molecule has regions with complementary bases.",
  ][i];
  $("result").textContent = cases[i];
  experiment.defaultPlaybackRate = player.playbackRate;
  experiment.src = "media/case" + i + ".mp3";
  experiment.playbackRate = player.playbackRate;
  document.querySelector(".review").onclick = () =>
    jump([49.58, 95.45, 121.78][i], true, true);
}
$("condition").onchange = condition;
condition();
const quiz = [
  [
    "Which three parts make up a nucleotide?",
    [
      "Sugar, amino acid and lipid",
      "Sugar, phosphate and nitrogenous base",
      "Phosphate, protein and base",
    ],
    1,
    "In both DNA and RNA a nucleotide includes a sugar, a phosphate group and a base.",
    25.71,
  ],
  [
    "What distinguishes ribose from deoxyribose at the 2′ carbon?",
    [
      "A second phosphate",
      "A different nitrogenous base",
      "A hydroxyl group in place of hydrogen",
    ],
    2,
    "Ribose has OH where deoxyribose has H. The difference is one oxygen atom.",
    49.58,
  ],
  [
    "Which DNA base pair has three hydrogen bonds?",
    ["Guanine and cytosine", "Adenine and thymine", "Adenine and uracil"],
    0,
    "G pairs with C through three hydrogen bonds. A pairs with T through two.",
    75.8,
  ],
  [
    "How can a single RNA strand form a paired stem?",
    [
      "It must first become DNA.",
      "Complementary regions of the same strand pair.",
      "Bases form covalent bonds with their partners.",
    ],
    1,
    "RNA can fold back on itself. A loop can connect the two sides of the stem.",
    126.42,
  ],
  [
    "Which RNA sequence pairs with a DNA template of 3′–TAC–5′?",
    ["5′–ATG–3′", "5′–UAC–3′", "5′–AUG–3′"],
    2,
    "RNA pairs A with template T, U with A and G with C. The two strands run in opposite directions.",
    147.36,
  ],
];
let index = 0,
  score = 0,
  marked = false;
function ask(focus) {
  marked = false;
  $("feedback").textContent = "";
  $("revisit").hidden = true;
  $("submit").hidden = false;
  $("submit").textContent = "Check answer";
  const [q, options] = quiz[index];
  $("practice").innerHTML =
    "<fieldset><legend>" +
    (index + 1) +
    " of 5 · " +
    q +
    "</legend>" +
    options
      .map(
        (s, i) =>
          '<label><input type="radio" name="option" value="' +
          i +
          '">' +
          s +
          "</label>",
      )
      .join("") +
    "</fieldset>";
  if (focus) $("practice").querySelector("input").focus();
}
$("reset").onclick = () => {
  index = score = 0;
  ask(true);
};
$("submit").onclick = () => {
  if (marked) {
    if (++index < quiz.length) return ask(true);
    $("submit").hidden = $("revisit").hidden = true;
    $("practice").textContent = "";
    $("feedback").textContent = "You answered " + score + " of 5 correctly.";
    $("reset").focus();
    return;
  }
  const answer = $("practice").querySelector("input:checked");
  if (!answer) {
    $("feedback").textContent = "Choose one answer first.";
    return;
  }
  const correct = +answer.value === quiz[index][2];
  if (correct) score++;
  $("feedback").textContent =
    (correct ? "Correct. " : "Review this idea. ") + quiz[index][3];
  $("practice").querySelector("fieldset").disabled = true;
  marked = true;
  $("revisit").hidden = false;
  $("revisit").onclick = () => jump(quiz[index][4], true, true);
  $("submit").textContent = index === 4 ? "See score" : "Next question";
};
ask(false);

const template = "TACGAT";
let transcript = true,
  built = "";
function renderStrands() {
  const n = built.length;
  const row = (text, left, right) =>
    '<div class="chain">' +
    [left, ...text, right]
      .map(
        (c, i) =>
          "<span" +
          (i === n + 1 && n < template.length ? ' class="active"' : "") +
          ">" +
          c +
          "</span>",
      )
      .join("") +
    "</div>";
  $("strands").innerHTML =
    "<strong>DNA template</strong>" +
    row(template, "3′", "5′") +
    "<strong>" +
    (transcript ? "RNA transcript" : "DNA partner") +
    "</strong>" +
    row(built.padEnd(template.length, "·"), "5′", "3′");
  $("step").textContent =
    n === template.length
      ? "Strand complete"
      : "Position " + (n + 1) + " of " + template.length;
}
function question() {
  return (
    "Which " +
    (transcript ? "RNA" : "DNA") +
    " base pairs with template " +
    template[built.length] +
    "?"
  );
}
function startPairing(useRNA) {
  transcript = useRNA;
  built = "";
  press($("dd"), !useRNA);
  press($("dr"), useRNA);
  $("bases").hidden = false;
  renderStrands();
  $("hint").textContent = question();
}
function pair(ch) {
  if (built.length === template.length) return;
  const base = template[built.length];
  const answer = { T: "A", A: transcript ? "U" : "T", G: "C", C: "G" }[base];
  if (ch !== answer) {
    $("hint").textContent =
      ch === (transcript ? "T" : "U")
        ? (transcript
            ? "Use uracil instead of thymine in RNA. "
            : "Use thymine instead of uracil in DNA. ") + question()
        : "Try another base. " + question();
    return;
  }
  built += ch;
  renderStrands();
  if (built.length === template.length) {
    $("bases").hidden = true;
    $("again").focus();
    $("hint").textContent =
      "Correct. You built 5′–" +
      built +
      "–3′. " +
      (transcript
        ? "Compare the DNA partner to see where T replaces U."
        : "Compare the RNA transcript to see where U replaces T.");
  } else
    $("hint").textContent =
      "Correct. " + base + " pairs with " + ch + ". " + question();
}
for (const ch of "ACGTU") {
  const b = document.createElement("button");
  b.textContent = ch;
  b.onclick = () => pair(ch);
  $("bases").append(b);
}
$("dd").onclick = () => startPairing(false);
$("dr").onclick = () => startPairing(true);
$("again").onclick = () => {
  startPairing(transcript);
  $("bases").firstChild.focus();
};
$("replay").onclick = () => jump(transcript ? 147.36 : 75.8, true, true);
startPairing(true);
