import numpy as np

from config import KOKORO_LANG_CODES, KOKORO_REPO, VOICES_DIR


class KokoroAdapter:
    name = "kokoro"

    def __init__(self):
        self.model = None
        self.pipelines = {}

    def load_model(self):
        from kokoro import KModel

        self.model = KModel(repo_id=KOKORO_REPO).to("cpu").eval()

    def pipeline_for(self, language):
        from kokoro import KPipeline

        code = KOKORO_LANG_CODES[language]
        if code not in self.pipelines:
            if self.model is None:
                self.load_model()
            self.pipelines[code] = KPipeline(lang_code=code, repo_id=KOKORO_REPO, model=self.model)
        return self.pipelines[code]

    def synthesize(self, text, language, voice):
        pipeline = self.pipeline_for(language)
        pieces = []
        for result in pipeline(text, voice=voice):
            if result.audio is not None:
                pieces.append(result.audio.detach().cpu().numpy())
        if not pieces:
            raise RuntimeError("kokoro returned no audio")
        return np.concatenate(pieces).astype(np.float32), 24000


class PiperAdapter:
    name = "piper"

    def __init__(self):
        self.voices = {}

    def voice_for(self, voice):
        from piper import PiperVoice

        if voice not in self.voices:
            path = VOICES_DIR / f"{voice}.onnx"
            if not path.exists():
                raise FileNotFoundError(f"missing voice file {path}")
            self.voices[voice] = PiperVoice.load(path)
        return self.voices[voice]

    def synthesize(self, text, language, voice):
        piper_voice = self.voice_for(voice)
        chunks = list(piper_voice.synthesize(text))
        if not chunks:
            raise RuntimeError("piper returned no audio")
        audio = np.concatenate([chunk.audio_float_array for chunk in chunks])
        return audio.astype(np.float32), chunks[0].sample_rate


ADAPTERS = {"kokoro": KokoroAdapter, "piper": PiperAdapter}