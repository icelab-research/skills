"""shared bits for the audio repair scripts: where the tools live and audio in/out.

audio goes through ffmpeg pipes, so any file ffmpeg reads (wav, mp4, mov) works as input
and nothing depends on a python audio library beyond numpy.
"""

import os
import subprocess
import sys
from pathlib import Path

TOOLS_ROOT = Path(os.environ.get("ICELAB_AUDIO_TOOLS", Path.home() / ".local/share/icelab/audio-tools"))
VENV_PYTHON = TOOLS_ROOT / "venv/bin/python"
INSTALL_HINT = f"run {Path(__file__).resolve().parent / 'install.sh'} first"


def use_tools_venv():
    """re-run the calling script inside the tools venv when numpy isn't importable here."""
    try:
        import numpy  # noqa: F401
        import onnxruntime  # noqa: F401
    except ImportError:
        if not VENV_PYTHON.exists():
            sys.exit(f"audio tools venv missing at {VENV_PYTHON}; {INSTALL_HINT}")
        if Path(sys.executable).resolve() == VENV_PYTHON.resolve():
            sys.exit(f"audio tools venv is incomplete; {INSTALL_HINT}")
        os.execv(str(VENV_PYTHON), [str(VENV_PYTHON), *sys.argv])


def read_mono(path, rate, start=None, duration=None):
    """decode the first audio stream to mono float32 at the given rate."""
    import numpy as np

    command = ["ffmpeg", "-v", "error"]
    if start is not None:
        command += ["-ss", str(start)]
    if duration is not None:
        command += ["-t", str(duration)]
    command += ["-i", str(path), "-map", "0:a:0", "-ac", "1", "-ar", str(rate), "-f", "f32le", "-"]
    result = subprocess.run(command, capture_output=True)
    if result.returncode != 0:
        sys.exit(f"could not decode audio from {path}: {result.stderr.decode().strip()[:300]}")
    return np.frombuffer(result.stdout, dtype=np.float32)


def write_wav(path, samples, rate):
    """write mono float samples as a 24-bit wav, the format the reel masters use."""
    import numpy as np

    command = ["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(rate), "-ac", "1", "-i", "-",
               "-c:a", "pcm_s24le", str(path)]
    subprocess.run(command, input=np.asarray(samples, dtype=np.float32).tobytes(), check=True)
