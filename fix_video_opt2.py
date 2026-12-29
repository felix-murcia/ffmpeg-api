import os

path = "/home/felix/Public/ffmpeg-cuda/src/modules/video_helper/video_optimizer.py"
with open(path, "r") as f:
    text = f.read()

# Replace hwaccel cuda entirely to allow CPU decode fallback
# (It will just use standard ffmpeg input then gpu encode)
text = text.replace('"-hwaccel",\n            "cuda",\n            "-hwaccel_output_format",\n            "cuda",', "")

# Replace the matroska hardcoding with mp4 and faststart
text = text.replace('"-f",\n                "matroska",', '"-f",\n                "mp4",\n                "-movflags",\n                "+faststart",')

with open(path, "w") as f:
    f.write(text)
