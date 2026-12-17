import json
import librosa

from config import srate, ASSETS_DIR
from instruments import inst_1, inst_2, inst_3, inst_6
from midi_mapper import estimate_reference_pitch
# ======== VIRTUAL MIDI KEYBOARD ========
# keyboard html, css and javascript



keyboard_reference_pitches = {}
keyboard_instruments = {
    "piano": inst_1,
    "viol": inst_2,
    "bass": inst_3,
    "pluck": inst_6
}

print("Analyzing virtual keyboard instrument samples...", flush=True)

for name, instrument in keyboard_instruments.items():
  audio, _ = librosa.load(str(ASSETS_DIR / f"{name}.wav"), sr=srate, mono=True)
  keyboard_reference_pitches[name] = float(estimate_reference_pitch(audio, instrument))

print("Virtual keyboard initialized successfully.", flush=True)

# With help of AI for the html, javascript and css,
# made a virtual midi piano keyboard UI
keyboard_html = """
<div id="virtual-piano">
    <label>Select Instrument:</label>

    <select id="instrument-select">
        <option value="piano">Piano</option>
        <option value="viol">Viol</option>
        <option value="bass">Bass</option>
        <option value="pluck">Pluck</option>
    </select>

    <div class="piano-keys">
"""

note_names = ["C", "C#", "D", "D#", "E", "F",
              "F#", "G", "G#", "A", "A#", "B"]

for note in range(48, 72):
    name = note_names[note % 12]
    key_type = "black" if "#" in name else "white"

    keyboard_html += f"""
        <button class="piano-key {key_type}"
                data-note="{note}">
            {name}
        </button>
    """

keyboard_html += "</div></div>"

keyboard_css = """
#virtual-piano {
    padding: 20px;
}

#instrument-select {
    padding: 8px;
    margin-bottom: 20px;
    color: black;
    background-color: white;
    width: 150px;
}

#instrument-select option {
    color: black;
    background-color: white;
}

.piano-keys {
    display: flex;
    justify-content: center;
    position: relative;
    user-select: none;
}

.piano-key {
    cursor: pointer;
    border: 1px solid #999;
    border-radius: 0 0 5px 5px;
    touch-action: none;
}

.piano-key.white {
    width: 45px;
    height: 180px;
    background: white;
    color: black;
    padding-top: 140px;
}

.piano-key.black {
    width: 28px;
    height: 110px;
    background: #222;
    color: white;
    margin-left: -14px;
    margin-right: -14px;
    z-index: 2;
}

.piano-key:active {
    background: #e8a8c0;
}
"""


keyboard_js = """
() => {
    const audioContext = new AudioContext();
    const buffers = {};
    const assetsDir = ASSETS_PATH;

    // Reference MIDI pitches for each instrument
    const referencePitches = REFERENCE_PITCHES;

    // Load an instrument sample
    async function loadInstrument(name) {
        if (!buffers[name]) {
            const response = await fetch(
                `/gradio_api/file=${encodeURI(assetsDir + "/" + name + ".wav")}`
            );

            if (!response.ok) {
                throw new Error(`Could not load ${name}.wav`);
            }

            const audio = await response.arrayBuffer();
            buffers[name] = await audioContext.decodeAudioData(audio);
        }

        return buffers[name];
    }

    // Play the selected instrument at a given MIDI pitch
    async function playNote(note) {
        await audioContext.resume();

        const instrument = document.getElementById(
            "instrument-select"
        ).value;

        const buffer = await loadInstrument(instrument);

        const source = audioContext.createBufferSource();
        source.buffer = buffer;

        // Pitch shift tonal instruments only
        if (instrument in referencePitches) {
            const steps = note - referencePitches[instrument];

            source.playbackRate.value = Math.pow(2, steps / 12);
        }

        // Control playback volume
        const gain = audioContext.createGain();
        gain.gain.value = 0.3;

        source.connect(gain);
        gain.connect(audioContext.destination);

        source.start();
    }

    // Handle piano key presses
    document.addEventListener("pointerdown", (event) => {
        const key = event.target.closest(".piano-key");

        if (key) {
            const note = Number(key.dataset.note);
            playNote(note).catch(console.error);
        }
    });
}
"""
# insert the reference pitches calculated by estimate_reference_pitch
keyboard_js = keyboard_js.replace(
    "REFERENCE_PITCHES",
    json.dumps(keyboard_reference_pitches)
)

# insert the assets directory path
keyboard_js = keyboard_js.replace(
    "ASSETS_PATH",
    json.dumps(ASSETS_DIR.as_posix())
)