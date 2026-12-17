print("Starting Single Sound Orchestra...", flush=True)

import gradio as gr
import librosa
import mido

from config import srate, DEFAULT_AUDIO, DEFAULT_MIDI, ASSETS_DIR
from midi_mapper import synth
from keyboard import keyboard_html, keyboard_css, keyboard_js

print("Audio processing and MIDI synthesis modules loaded.", flush=True)
# Single Sound Orchestra Application using Gradio
def generate_composition(audio_file, midi_file):

    clip, _ = librosa.load(audio_file, sr=srate, mono=True)

    midi_in = mido.MidiFile(midi_file)

    composition = synth(clip, midi_in)

    return srate, composition


# updates the interactivity of the generate button once both inputs have been given
def validate_inputs(audio_file, midi_file):
    return gr.update(interactive= (audio_file is not None and midi_file is not None))


with gr.Blocks(css=keyboard_css, js=keyboard_js) as demo:
    gr.Markdown("# Single Sound Orchestra")
    gr.Markdown("Transform one sound into an entire orchestra.")

    # uses Rows and columns to align UI components
    with gr.Row():
        with gr.Column():
            audio_input = gr.Audio(
                label="Source Audio",
                type="filepath",
                sources=["upload"]
            )

            default_audio = gr.Checkbox(
                label="Use default audio",
                value=False
            )

        with gr.Column():
            midi_input = gr.File(
                label="MIDI Composition",
                file_types=[".mid", ".midi"]
            )

            default_midi = gr.Checkbox(
                label="Use default MIDI",
                value=False
            )

    # Load or clear the default files
    default_audio.change(
        fn=lambda checked: DEFAULT_AUDIO if checked else None,
        inputs=default_audio,
        outputs=audio_input
    )

    default_midi.change(
        fn=lambda checked: DEFAULT_MIDI if checked else None,
        inputs=default_midi,
        outputs=midi_input
    )

    generate_button = gr.Button("Generate Orchestra", interactive=False)

    # Listen for changes so that user can only click generate button once audio and midi inputs are given
    audio_input.change(
        fn=validate_inputs,
        inputs=[audio_input, midi_input],
        outputs=generate_button
    )

    midi_input.change(
        fn=validate_inputs,
        inputs=[audio_input, midi_input],
        outputs=generate_button
    )


    # there is a bug causing the waveform to not be visible on the output for some reason...
    output_audio = gr.Audio(
        label="Your Composition",
        interactive=False,
        streaming=False,
        waveform_options=gr.WaveformOptions(
            show_recording_waveform=True
        )
    )

    generate_button.click(
        fn=generate_composition,
        inputs=[audio_input, midi_input],
        outputs=output_audio
    )
    gr.Markdown("## Instrument Preview")

    gr.HTML(keyboard_html)

if __name__ == "__main__":
    print("Setup complete! Launching Single Sound Orchestra...", flush=True)
    demo.launch(
        allowed_paths=[str(ASSETS_DIR)],
        show_error=True
    )