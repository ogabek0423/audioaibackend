import os
import warnings
import numpy as np
import soundfile as sf
import torch

warnings.filterwarnings("ignore", category=UserWarning, module="df")
warnings.filterwarnings("ignore", category=UserWarning, module="torchaudio")

from df import init_df, enhance

model = None
df_state = None


def load_model():
    global model, df_state
    if model is None:
        print("🔄 DeepFilterNet modeli yuklanmoqda...")
        model, df_state, _ = init_df()
        print("✅ DeepFilterNet muvaffaqiyatli yuklandi!")
    return model, df_state


def clean_audio(input_path: str, output_path: str):
    global model, df_state
    load_model()

    # Audio yuklash
    audio, sr = sf.read(input_path)

    # 48 kHz ga o'tkazish
    if sr != 48000:
        import torchaudio
        waveform = torch.from_numpy(audio).float()

        if audio.ndim == 1:
            waveform = waveform.unsqueeze(0)
        else:
            waveform = waveform.T

        resampler = torchaudio.transforms.Resample(orig_freq=sr, new_freq=48000)
        waveform = resampler(waveform)

        audio = waveform.squeeze().numpy() if waveform.dim() > 1 else waveform.numpy()
        sr = 48000

    # Mono qilish
    if audio.ndim > 1:
        audio = np.mean(audio, axis=1)

    audio = audio.astype(np.float32)

    # 🔹 numpy → tensor
    audio_tensor = torch.from_numpy(audio)

    # 🔹 shape (1, samples) qilish
    if audio_tensor.dim() == 1:
        audio_tensor = audio_tensor.unsqueeze(0)

    # Tozalash
    enhanced = enhance(model, df_state, audio_tensor)

    # 🔹 tensor → numpy
    enhanced = enhanced.squeeze().cpu().numpy()

    # Saqlash
    sf.write(output_path, enhanced, sr)

    return output_path