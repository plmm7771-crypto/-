import os
import subprocess
from faster_whisper import WhisperModel

youtube_url = os.environ.get("YOUTUBE_URL")
start_time = os.environ.get("START_TIME", "00:00:00")
duration = os.environ.get("DURATION", "45")

# 1. تحميل المقطع المطلوب فقط من يوتيوب
print("Downloading clip...")
subprocess.run([
    "yt-dlp",
    "-f", "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
    "--download-sections", f"*{start_time}-inf",
    "-o", "raw.mp4",
    youtube_url
], check=True)

# قص المدة المطلوبة بدقة
subprocess.run([
    "ffmpeg", "-y", "-i", "raw.mp4",
    "-t", str(duration),
    "-c:v", "libx264", "-c:a", "aac",
    "clip.mp4"
], check=True)

# 2. تفريغ الكلام العربي بتوقيت كل كلمة
print("Transcribing audio...")
model = WhisperModel("small", device="cpu", compute_type="int8")
segments, _ = model.transcribe("clip.mp4", language="ar", word_timestamps=True)

# 3. إنشاء ملف ترجمة ASS (ستايل كلاود: أبيض + الكلمة المنطوقة بالأخضر)
def fmt_time(seconds):
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    cs = int((seconds - int(seconds)) * 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"

ass_header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Noto Sans Arabic,78,&H00FFFFFF,&H0000FF00,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,4,2,2,60,60,260,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

events = []
for segment in segments:
    words = [w for w in (segment.words or []) if w.word.strip()]
    # تقسيم الكلام إلى مجموعات من 3 كلمات لتظهر بشكل مريح مثل الفيديو
    chunk_size = 3
    for i in range(0, len(words), chunk_size):
        chunk = words[i:i + chunk_size]
        for idx, active in enumerate(chunk):
            parts = []
            for j, w in enumerate(chunk):
                text = w.word.strip()
                if j == idx:
                    # تلوين الكلمة الحالية بالأخضر
                    parts.append(f"{{\\c&H0000E600&}}{text}{{\\c&H00FFFFFF&}}")
                else:
                    parts.append(text)
            line = " ".join(parts)
            events.append(f"Dialogue: 0,{fmt_time(active.start)},{fmt_time(active.end)},Default,,0,0,0,,{line}")

with open("subs.ass", "w", encoding="utf-8") as f:
    f.write(ass_header + "\n".join(events))

# 4. تحويل الفيديو إلى عمودي (9:16) مع خلفية ضبابية ودمج الكابشن
print("Rendering final video...")
vf_filter = (
    "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=25:5[bg];"
    "[0:v]scale=1080:-2[fg];"
    "[bg][fg]overlay=(W-w)/2:(H-h)/2,ass=subs.ass"
)

subprocess.run([
    "ffmpeg", "-y", "-i", "clip.mp4",
    "-filter_complex", vf_filter,
    "-c:v", "libx264", "-preset", "fast", "-crf", "23",
    "-c:a", "aac", "-b:a", "128k",
    "output.mp4"
], check=True)
print("Done!")
