import mido
import numpy as np
import librosa

from config import srate
from instruments import inst_1, inst_2, inst_3, inst_4, inst_5, inst_6
# ======== MIDI DICTIONARIES, PARSING, and COMPOSITION ========



# ======== 2 MIDI DICTIONARIES ========
#  - Melodic Instruments (channels 0-8 and 10-15)
#     since melodic instruments use program number to determine which
#     instrument to play and note number determines the pitch of that
#     instrument
#     -> key = midi program number
#     -> value = instrument function

# - Percussion Instruments (channel 10 (9 in mido))
#     program numbers are generally ignored for percussion instruments
#     note number determines which percussion instrument to play
#     -> key = midi note number
#     -> value = instrument function


# ======== MELODIC INSTRUMENT DICTIONARY ========
midi_dict = {}

instrument_groups = [
    # Piano
    (0, 5, inst_1),       # Acoustic and electric pianos
    (6, 7, inst_6),       # Harpsichord, clavinet

    # Chromatic Percussion
    (8, 10, inst_1),      # Celesta, glockenspiel, music box
    (11, 13, inst_6),     # Vibraphone, marimba, xylophone
    (14, 14, inst_1),     # Tubular bells
    (15, 15, inst_6),     # Dulcimer

    # Organ
    (16, 23, inst_2),     # Organs, accordion, harmonica

    # Guitar
    (24, 31, inst_6),     # Acoustic and electric guitars

    # Bass
    (32, 39, inst_3),     # Acoustic, electric and synth bass

    # Strings
    (40, 42, inst_2),     # Violin, viola, cello
    (43, 43, inst_3),     # Contrabass
    (44, 44, inst_2),     # Tremolo strings
    (45, 46, inst_6),     # Pizzicato strings, harp
    (47, 47, inst_3),     # Timpani

    # Ensemble
    (48, 54, inst_2),     # String ensembles, choirs, synth voice
    (55, 55, inst_1),     # Orchestra hit

    # Brass
    (56, 57, inst_2),     # Trumpet, trombone
    (58, 58, inst_3),     # Tuba
    (59, 63, inst_2),     # Muted trumpet, horn, synth brass

    # Reed
    (64, 69, inst_2),     # Saxophones, oboe, English horn
    (70, 70, inst_3),     # Bassoon
    (71, 71, inst_2),     # Clarinet

    # Pipe
    (72, 79, inst_2),     # Flutes, whistles, pipes

    # Synth Lead
    (80, 86, inst_2),     # Square, sawtooth and other leads
    (87, 87, inst_3),     # Bass + lead

    # Synth Pad
    (88, 95, inst_2),     # Sustained synth pads

    # Synth Effects
    (96, 96, inst_5),     # Rain
    (97, 97, inst_2),     # Soundtrack
    (98, 98, inst_1),     # Crystal
    (99, 99, inst_2),     # Atmosphere
    (100, 100, inst_1),   # Brightness
    (101, 101, inst_5),   # Goblins
    (102, 103, inst_2),   # Echoes, sci-fi

    # Ethnic
    (104, 108, inst_6),   # Sitar, banjo, shamisen, koto, kalimba
    (109, 110, inst_2),   # Bagpipe, fiddle
    (111, 111, inst_2),   # Shanai

    # Percussive
    (112, 113, inst_1),   # Tinkle bell, agogo
    (114, 115, inst_6),   # Steel drums, woodblock
    (116, 118, inst_3),   # Taiko, melodic tom, synth drum
    (119, 119, inst_4),   # Reverse cymbal

    # Sound Effects
    (120, 120, inst_6),   # Guitar fret noise
    (121, 122, inst_5),   # Breath noise, seashore
    (123, 124, inst_4),   # Bird tweet, telephone ring
    (125, 126, inst_5),   # Helicopter, applause
    (127, 127, inst_4)    # Gunshot
]

for start, end, instrument in instrument_groups:
    for program in range(start, end + 1):
        midi_dict[program] = instrument


# ======== PERCUSSION INSTRUMENT DICTIONARY ========
# maps all 47 General MIDI percussion instruments (note numbers 35-81)

percussion_dict = {
    35: inst_3,  # Acoustic Bass Drum
    36: inst_3,  # Bass Drum 1
    37: inst_4,  # Side Stick
    38: inst_4,  # Acoustic Snare
    39: inst_4,  # Hand Clap
    40: inst_4,  # Electric Snare
    41: inst_3,  # Low Floor Tom
    42: inst_4,  # Closed Hi-Hat
    43: inst_3,  # High Floor Tom
    44: inst_4,  # Pedal Hi-Hat
    45: inst_3,  # Low Tom
    46: inst_4,  # Open Hi-Hat
    47: inst_3,  # Low-Mid Tom
    48: inst_3,  # Hi-Mid Tom
    49: inst_4,  # Crash Cymbal 1
    50: inst_3,  # High Tom
    51: inst_4,  # Ride Cymbal 1
    52: inst_4,  # Chinese Cymbal
    53: inst_4,  # Ride Bell
    54: inst_5,  # Tambourine
    55: inst_4,  # Splash Cymbal
    56: inst_6,  # Cowbell
    57: inst_4,  # Crash Cymbal 2
    58: inst_5,  # Vibraslap
    59: inst_4,  # Ride Cymbal 2
    60: inst_6,  # Hi Bongo
    61: inst_3,  # Low Bongo
    62: inst_6,  # Mute Hi Conga
    63: inst_6,  # Open Hi Conga
    64: inst_3,  # Low Conga
    65: inst_6,  # High Timbale
    66: inst_3,  # Low Timbale
    67: inst_6,  # High Agogo
    68: inst_6,  # Low Agogo
    69: inst_5,  # Cabasa
    70: inst_5,  # Maracas
    71: inst_4,  # Short Whistle
    72: inst_4,  # Long Whistle
    73: inst_5,  # Short Guiro
    74: inst_5,  # Long Guiro
    75: inst_6,  # Claves
    76: inst_6,  # Hi Wood Block
    77: inst_6,  # Low Wood Block
    78: inst_5,  # Mute Cuica
    79: inst_5,  # Open Cuica
    80: inst_4,  # Mute Triangle
    81: inst_4,  # Open Triangle
    82: inst_5   # Shaker
}

# ======== REFERENCE PITCH ESTIMATOR ========
# need to get the reference pitch of the audios created by instrument functions so 
# that we know how much to pitch shift the audios output in our single sound orchestra

def estimate_reference_pitch(audio, instrument):

    # In case fundamental frequency estimation fails
    fallback_pitches = {
        inst_1: 57,
        inst_2: 57,
        inst_3: 45,
        inst_6: 45
    }

    # Convert stereo to mono if needed
    if audio.ndim == 2:
        audio = np.mean(audio, axis=0)

    # Estimate fundamental frequency
    f0, voiced_flag, voiced_probs = librosa.pyin(
        audio,
        fmin=librosa.note_to_hz("E1"),
        fmax=librosa.note_to_hz("C7"),
        sr=srate,
        frame_length=4096,
        hop_length=512
    )

    # Remove unvoiced frames
    valid_f0 = f0[~np.isnan(f0)]

    # Use fallback pitch if no fundamental frequency is detected
    if len(valid_f0) == 0:
        print("Using fallback pitch for", instrument.__name__)
        return fallback_pitches[instrument]

    # Find the representative fundamental frequency
    frequency = np.median(valid_f0)

    # Convert frequency to MIDI pitch
    pitch = librosa.hz_to_midi(frequency)

    return float(pitch)



# ======== TEMPO MAP GENERATOR ========
# output needs o take tempo changes into account, create a tempo map
def create_tempo_map(midi_file):
  tempo = 500000 # default midi tempo (120 bpm)
  ticks = 0
  seconds = 0

  tempo_map = [(0,0, tempo)]

  for msg in mido.merge_tracks(midi_file.tracks):
    ticks += msg.time
    seconds += mido.tick2second(msg.time, midi_file.ticks_per_beat, tempo)

    if msg.type == 'set_tempo':
      tempo = msg.tempo
      tempo_map.append((ticks, seconds, tempo))

  return tempo_map

# takes midi time (ticks) and converts it to sample index
def ticks_to_samples(ticks, tempo_map, ticks_per_beat):
    for start_tick, start_seconds, tempo in reversed(tempo_map):
      if ticks >= start_tick:
        seconds = start_seconds + mido.tick2second(ticks - start_tick, ticks_per_beat, tempo)
        
        sample_index = int(round(seconds * srate))
        return sample_index


# ======== INSTRUMENT COPY + PITCH SHIFT ========
def copy_inst(i, instrument, velocity, pitch, reference_pitches):
    amp = velocity / 127

    # don't pitch shift hi-hats or shakers
    if instrument == inst_4 or instrument == inst_5:
        return i * amp

    # shift the pitch relative to the instrument's reference pitch
    n = pitch - reference_pitches[instrument]
    
    # Mono channel audio
    if i.ndim == 1:
        shifted_note = librosa.effects.pitch_shift(i, sr=srate, n_steps=n, bins_per_octave=12)
    # Stereo (multi channel) audio 
    else:
        shifted_note = []
        for channel in i:
          shifted_note.append(librosa.effects.pitch_shift(channel, sr=srate, n_steps=n, bins_per_octave=12))
        
        shifted_note = np.array(shifted_note)

    return shifted_note * amp    



# ======== PARSER ========
def track_to_part(track, clip, instrument_samples, note_cache, tempo_map, ticks_per_beat, reference_pitches):
    p_dict = dict(track_name="None", curr_vel=0, curr_note=0, curr_on_time=0, curr_tempo=0, curr_num=0, curr_denom=0, curr_cpc=0, curr_32=0)
    p_arr = []

    # store current midi program for each channel
    channel_programs = {}

    absolute_ticks = 0
    # iterate through midi messages
    for msg in track:
        absolute_ticks += msg.time
        if msg.is_meta:
            meta_dict = msg.dict()
            meta_type = msg.type
            meta_name = meta_dict.get("name")
            meta_time = meta_dict.get("time")
            meta_num = meta_dict.get("numerator")
            meta_denom = meta_dict.get("denominator")
            meta_cpc = meta_dict.get("clocks_per_click")
            meta_32 = meta_dict.get("notated_32nd_notes_per_beat")
            meta_key = meta_dict.get("key")
            meta_tempo = meta_dict.get("tempo")
            meta_port = meta_dict.get("port")

            if meta_type == "track_name":
                p_dict["track_name"] = meta_name

            if meta_type == "set_tempo":
                p_dict["curr_tempo"] = meta_tempo

            if meta_type == "time_signature":
                p_dict["curr_num"] = meta_num
                p_dict["curr_denom"] = meta_denom
                p_dict["curr_cpc"] = meta_cpc
                p_dict["curr_32"] = meta_32

        if not msg.is_meta:
            msg_dict = msg.dict()
            msg_type = msg.type
            msg_time = msg_dict.get("time")
            msg_note = msg_dict.get("note")
            msg_vel = msg_dict.get("velocity")
            msg_ch = msg_dict.get("channel")
            msg_prgm = msg_dict.get("program")

            # handle program changes and store in channel_programs
            if msg_type == "program_change":
                channel_programs[msg_ch] = msg_prgm

            # handle note off messages?


            if msg_type == "note_on" and msg_vel > 0:
              # select instrument using midi dictionaries
              if msg_ch == 9:
                # percussion channel = use percussion dict to get the correct instrument (default = hihat)
                instrument = percussion_dict.get(msg_note, inst_4)

              else:
                # get instrument from program num from melodic instrument dict
                program = channel_programs.get(msg_ch, 0)
                instrument = midi_dict.get(program, inst_1)
                pitch = msg_note
              
              # generate each base instrument only once
              if instrument not in instrument_samples:
                instrument_samples[instrument] = instrument(clip)

                if instrument != inst_4 and instrument != inst_5:
                  # save the reference pitch of the instrument for pitch shifting reference later
                  reference_pitches[instrument] = estimate_reference_pitch(instrument_samples[instrument], instrument)
              
              # hi-hats and shakers dont need pitch shifting
              if instrument == inst_4 or instrument == inst_5:
                pitch = 0
              elif msg_ch == 9:
                pitch = reference_pitches[instrument]
              else:
                pitch = msg_note
              
              # keep a note cache so that each unique instrument/pitch combination 
              # only gets generated once and can be looked up next time so save time
              key = (instrument, pitch)

              if key not in note_cache:
                note_cache[key] = copy_inst(
                    instrument_samples[instrument],
                    instrument,
                    velocity=127, # double check this
                    pitch = pitch,
                    reference_pitches=reference_pitches
                )
              
              # adjust velocity
              i = note_cache[key] * (msg_vel / 127)

              # convert stereo to mono if needed
              if i.ndim==2:
                i = np.mean(i, axis=0)
              
              onset_sample = ticks_to_samples(absolute_ticks, tempo_map, ticks_per_beat)
              p_arr.append((onset_sample, i))
              p_dict["curr_vel"] = msg_vel
              p_dict["curr_note"] = msg_note
              p_dict["curr_on_time"] = msg_time

    return p_dict, p_arr


# ======== TRACK SYNTHESIZER ========
def synth(clip, midi_in):
  all_notes = []

  instrument_samples = {}
  note_cache = {}
  reference_pitches = {}

  tempo_map = create_tempo_map(midi_in)

  for i, track in enumerate(midi_in.tracks):
      d, a = track_to_part(track, clip, instrument_samples, note_cache, tempo_map, midi_in.ticks_per_beat, reference_pitches)
      all_notes.extend(a)

  # length of final composition
  total_samples = int(np.ceil(midi_in.length * srate))

  for onset, note in all_notes:
    total_samples = max(total_samples, onset + len(note))

  # initialize audio 
  arr_final = np.zeros(total_samples)

  for onset, note in all_notes:
    arr_final[onset:onset+len(note)] += note
  
  # prevent clipping 
  peak = np.max(np.abs(arr_final))
  if peak > 1.0:
    arr_final /= peak


  return arr_final