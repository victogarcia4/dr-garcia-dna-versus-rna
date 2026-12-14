# DNA versus RNA handoff · December 14, 2026

## Six-lesson navigation · December 14, 2026

[Production](https://dr-garcia-dna-versus-rna.netlify.app/) · [GitHub](https://github.com/victogarcia4/dr-garcia-dna-versus-rna) · [Release snapshot](https://6b2028cf61fd791c385d38bf--dr-garcia-dna-versus-rna.netlify.app/)

[Chapter 4 Metabolism](https://dr-garcia-chapter-4.netlify.app/) lists five lessons including [DNA Replication](https://dr-garcia-dna-replication.netlify.app/). [Cell Cycle](https://dr-garcia-cell-cycle.netlify.app/) belongs to Chapter 3. Each lesson header links to the other five lessons and the Chapter 4 home. The current page is marked.

The instructor portrait is 30% smaller in both dimensions in the footer (4.9 rem) and closing credits (161 pixels at 1080p). The earlier master and web video are backed up locally under `production/cache/credit-update`. Audio and subtitle stream contents, frame counts and timing were checked against the originals. The current master and upload ZIP stay local. The repository contains the 720p web video and source.

| Current file | Bytes | SHA-256 |
| --- | ---: | --- |
| `Video/DNA versus RNA.mp4` | 188,292,415 | `92997db239c8a7d57f18cbd4cafbdeaee49284be7d2c13f248535bba8cdcb5af` |
| `app/media/dna-versus-rna.mp4` | 48,348,762 | `6b668dad6bf8bd21d222c1a3d8b0f4caeda7d2594a2fbb748c51eca741fc6b0e` |

The `dna-versus-rna-netlify.zip` archive was rebuilt and checked against the app files. Chrome checks covered link targets, keyboard focus, a 320 to 1366 pixel viewport range, 200% text, extra letter spacing and high contrast. Human review of the science, speech, captions, screen reader behavior and physical mobile devices remains open.

## Previous releases

The following records describe earlier versions. Use the file sizes, checksums and navigation above for this release.

[Production](https://dr-garcia-dna-versus-rna.netlify.app/) · [Verified deployment](https://6b202261507805f6d3a78fb0--dr-garcia-dna-versus-rna.netlify.app/) · [GitHub](https://github.com/victogarcia4/dr-garcia-dna-versus-rna) · [Student chapter home](https://dr-garcia-chapter-4.netlify.app/)

## Files

The separate Desktop folder is `DNA versus RNA`. The static site uses `app` as its Netlify publish directory. It was deployed directly through the CLI. Automatic deployment on Git push is not configured. The repository contains the entire app, the 720p video and the generator. Keep a separate backup of the local master.

| Location | Contents |
| --- | --- |
| Video/DNA versus RNA.mp4 | 1080p master with AAC audio, English subtitles, eight instructional chapters plus credits and 4,801 frames at 24 fps. 188,337,969 bytes |
| Video/DNA versus RNA.en.vtt and Video/DNA versus RNA.txt | Captions and descriptive transcript |
| app/media/dna-versus-rna.mp4 | 720p web copy with fast start, 48,327,036 bytes. Duration 3 minutes 20 seconds |
| app/index.html | Player, still listening mode, transcript, DNA and RNA pairing activity, eight structures, three recorded scenarios, five practice questions and links to all Chapter 4 lessons |
| dna-versus-rna-netlify.zip | Verified upload archive with index.html at the root plus Netlify headers |

## Teaching and production notes

Chapter 4 outline §4.5, especially parts C and F, guided the terminology. See [the chapter map](plan.md). The comparison uses standard cellular DNA and RNA. A DNA template is displayed from 3′ to 5′ so its complement can be read from 5′ to 3′. The example is for complementary base pairing only. The activity distinguishes the DNA partner from the RNA transcript. Nonstandard base pairing, modified bases and detailed replication chemistry are outside this short lesson.

The base diagrams show ring counts and hydrogen bonds schematically. The sugars emphasize the 2′ position and omit other substituents. The animation separates the subunits for clarity and uses a cutaway view for transcription. The moving markers, scales, colors and timing are illustrations. The RNA hairpin and the folded tRNA are distinct examples.

The lesson draws on Alberts et al., [The Chemical Components of a Cell](https://www.ncbi.nlm.nih.gov/books/NBK26883/), [From DNA to RNA](https://www.ncbi.nlm.nih.gov/books/NBK26887/) and [From RNA to Protein](https://www.ncbi.nlm.nih.gov/books/NBK26829/), and NHGRI’s [Base Pair](https://www.genome.gov/genetics-glossary/Base-Pair). The renderer adapts [Protein Synthesis](https://github.com/victogarcia4/dr-garcia-protein-synthesis/tree/a457ea30f8ce841f39e1ac2207f1df61edc258c9/production). RCSB PDB models [5FLM](https://www.rcsb.org/structure/5FLM), [1EHZ](https://www.rcsb.org/structure/1EHZ) and [4UG0](https://www.rcsb.org/structure/4UG0) illustrate mammalian RNA polymerase II, yeast transfer RNA and the human ribosome. Synthetic narration uses Kokoro v1 af_heart, US English, speed 1.02. Campus and instructor assets come from the Lone Star teaching package.

## Rebuild on Windows

Preview with `python production/preview.py` at [localhost](http://127.0.0.1:4496/). Rendering uses Python 3.12, the packages in production/requirements.txt, Segoe UI fonts and OpenGL 3.3. Set KOKORO_DIR to the folder with kokoro-v1.0.onnx and voices-v1.0.bin. The first run downloads the required structures. Preserve earlier exports before rebuilding.

~~~powershell
python -X utf8 production/voice.py
python -X utf8 production/movie.py
python -X utf8 production/movie.py render
python -X utf8 production/package.py
python -X utf8 production/archive.py
~~~

The second command renders sample frames. Recheck scene timing, still positions, transcript text, player duration and study links if editing narration. Regenerate cached speech after a voice change. The local master, ZIP, model files and caches stay out of Git.

## Verification

- Both MP4s decoded through the end with FFmpeg. Inspected chapter frames. All 52 WebVTT cues match the narration script in order without overlaps. Chrome loaded the track and the 31-line local fallback.
- Local and production Chrome checks covered playback, speed, all eight chapter seeks, transcript seeking, still listening, both complementary strands, retry feedback, eight structure selections, three audio scenarios, quiz scoring and reset, shortcuts, preference persistence, reset and OS reduced motion.
- Verified all 23 deployed files byte for byte, including the web MP4 in HTTP 206 ranges. Opened the home and sibling links by keyboard. Checked reflow down to 320 CSS pixels and at 200% text, expanded spacing and high contrast.
- Faculty content review, full human caption and pronunciation review, assistive technology, physical devices and other browsers remain open. WCAG 2.2 AA is a design target.

~~~text
a6b971c51090d1c4159948b1d4355ea961a4ff568bdcc81c1ef38d113d900b52  Video/DNA versus RNA.mp4
da9aff49fc05699cc0592d33cf93bc57ae0bae04f957d7f7117c783daec5d91a  app/media/dna-versus-rna.mp4
~~~
