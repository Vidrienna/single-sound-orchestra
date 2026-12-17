import numpy as np
import librosa

from scipy.signal import medfilt
from config import srate

from audio_processing import (
    ks_filter,
    freeverb,
    filter_mag_peaks,
    wsola_time_stretch,
    generate_adsr_envelope,
    ping_pong,
    crude_filtering,
    autotune,
    ks_nonlinear,
    get_concat_mels,
    flat_magnitude_reconstruct,
    pluck
)
# Instruments

# Instrument 1: Piano (Piano, Piano 2)
def inst_1(clip):
   #, tempo, on_time, off_time, velocity, pitch):
    fullex = ks_filter(clip, int(round(srate/440-0.5)), invert=True)
    fullex_rev = freeverb(fullex, srate, decay=np.inf, damp=0.8, mix=1.0, tail=5)

    fullex_rev_rand_ch1 = filter_mag_peaks(fullex_rev[0], 1000, strategy='random')
    fullex_rev_rand_ch2 = filter_mag_peaks(fullex_rev[1], 1000, strategy='random')

    hh_stretched1 = wsola_time_stretch(fullex_rev_rand_ch1, 0.0396341463)
    hh_stretched2 = wsola_time_stretch(fullex_rev_rand_ch2, 0.0396341463)

    adsr = [(1, 0.01), (0.8, 0.4), (0.8, 0.8)]
    env = generate_adsr_envelope(len(hh_stretched1)/srate, adsr)

    res = np.array([hh_stretched1 * env, hh_stretched2 * env])

    # PATCH FIX: pitch shift each stereo channel separately
    note1 = librosa.effects.pitch_shift(
        res[0], sr=srate, n_steps=0.13, bins_per_octave=24
    )

    note2 = librosa.effects.pitch_shift(
        res[1], sr=srate, n_steps=0.13, bins_per_octave=24
    )

    note = np.array([note1, note2])

    return note

# Instrument 2: Viol (Violin, Violoncello)
def inst_2(clip):
#, tempo, on_time, off_time, velocity, pitch):
    pingpong = ping_pong(clip, 5000, srate, tail=0)
    pingpong_ch1 = pingpong[0]
    pingpong_ch2 = pingpong[1]
    pingpong_frames1 = filter_mag_peaks(pingpong_ch1, 500, strategy='frames', arg2=2**15)
    pingpong_frames2 = filter_mag_peaks(pingpong_ch2, 500, strategy='frames', arg2=2**15)
    pingpong_frames_hp1 = crude_filtering(pingpong_frames1, (0., 0.1))
    pingpong_frames_hp2 = crude_filtering(pingpong_frames2, (0., 0.1))

    adsr = [(1, 0.1), (0.8, 0.7), (0.2, 0.75)]
    env = generate_adsr_envelope(11025/srate, adsr)

    env_v1 = wsola_time_stretch(pingpong_frames_hp1[:11025] * env, 3)
    env_v2 = wsola_time_stretch(pingpong_frames_hp2[:11025] * env, 3)

    v1_shift = librosa.effects.pitch_shift(env_v1, sr=srate, n_steps=-16, bins_per_octave=24)
    v2_shift = librosa.effects.pitch_shift(env_v2, sr=srate, n_steps=-16, bins_per_octave=24)

    frame_length = 4096
    hop_length = 1024

    a1 = np.array([57]) # np.linspace(56.75, 57.25, num=30)

    auto_1 = autotune(v1_shift, a1, medfilt(np.full(100, 220.), kernel_size=3))
    auto_2 = autotune(v2_shift, a1, medfilt(np.full(100, 220.), kernel_size=3))

    note = np.array((auto_1, auto_2))

    return note

# Instrument 3: Low Bass (Bass Guitar)
def inst_3(clip):
   #, tempo, on_time, off_time, velocity, pitch):
    window = filter_mag_peaks(clip, 100, strategy='window', arg2=200)
    window_fb = ks_nonlinear(window, 500)
    window_fb_lp = crude_filtering(window_fb, (.03, 1.))

    adsr = [(1, 0.01), (0.8, 0.4), (0.8, 0.8)]
    env = generate_adsr_envelope(len(window_fb_lp)/srate, adsr)

    res = wsola_time_stretch(window_fb_lp * env, 0.1)

    note = librosa.effects.pitch_shift(res, sr=srate, n_steps=4.22, bins_per_octave=24)

    return note

# Instrument 4: Hi-Hat (Drum Kit)
def inst_4(clip):
   #, tempo, on_time, off_time, velocity, pitch=0):
    low_peak_diner = filter_mag_peaks(clip[0:4*srate], 10000, strategy='lowest')

    adsr = [(1, 0), (0.5, 0.3), (0.4, 0.6)]
    hh_env = generate_adsr_envelope(len(low_peak_diner)/srate, adsr)

    note = wsola_time_stretch(low_peak_diner * hh_env, 0.05)

    return note

# Instrument 5: Shaker (Shaker)
def inst_5(clip):
   # tempo, on_time, off_time, velocity, pitch=0):
    shake_hp = crude_filtering(get_concat_mels(clip)[1], (0., 0.35))
    shake_fast = wsola_time_stretch(shake_hp.astype(np.float64), 0.5)
    shaker = ping_pong(shake_fast, 3300, srate, decay=0.6, tail=1.5)

    adsr = [(1, 0.05), (1, 0.3), (1, 0.8)]
    sh_env = generate_adsr_envelope(7000.0/srate, adsr)

    note = np.array((shaker[0][:7000] * sh_env, shaker[1][:7000] * sh_env))

    return note

# Instrument 6: Pluck (Marimba)
def inst_6(clip):
   #, tempo, on_time, off_time, velocity, pitch):
    fm_burst = flat_magnitude_reconstruct(clip[:int(0.08 * srate)])
    pluck_bass = pluck(fm_burst, 110.0, 5, srate)
    pluck_bass_lp = crude_filtering(pluck_bass, (0.06, 1.))

    res = wsola_time_stretch(pluck_bass_lp, 0.06)

    return res
