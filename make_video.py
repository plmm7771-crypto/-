import asyncio
import edge_tts
import arabic_reshaper
from bidi.algorithm import get_display
from moviepy.editor import ColorClip, TextClip, CompositeVideoClip, AudioFileClip

# النص الذي سيتم نطقه وعرضه (تقدر تغيره لأي نص تبيه)
RAW_TEXT = "مرحباً بك في نظام صناعة الفيديوهات التلقائي! تم إنشاء هذا الفيديو والصوت بالكامل عبر جيت هب."

# 1. توليد الصوت بالذكاء الاصطناعي (صوت عربي سعودي)
VOICE = "ar-SA-HamedNeural"
AUDIO_FILE = "voice.mp3"

async def generate_voice():
    communicate = edge_tts.Communicate(RAW_TEXT, VOICE)
    await communicate.save(AUDIO_FILE)

asyncio.run(generate_voice())

# 2. تجهيز النص العربي لكي يظهر بشكل صحيح (غير مقطع ولا مقلوب)
import textwrap

lines = textwrap.wrap(RAW_TEXT, width=28)
bidi_text = "\n".join(get_display(arabic_reshaper.reshape(line)) for line in lines)
# 3. تحميل الصوت لمعرفة مدة الفيديو تلقائياً
audio = AudioFileClip(AUDIO_FILE)
duration = audio.duration + 0.5  # إضافة نصف ثانية في النهاية

# إعدادات الفيديو العمودي (تيك توك / يوتيوب شورتس)
width, height = 1080, 1920

# خلفية داكنة أنيقة
bg = ColorClip(size=(width, height), color=(18, 22, 38), duration=duration)

# إنشاء النص مع تأثير دخول وخروج ناعم (Fade)
txt = TextClip(
    bidi_text,
    fontsize=65,
    color="white",
    font="Noto-Sans-Arabic-Bold",
    method="caption",
    size=(width - 140, None),
    align="center"
).set_duration(duration).crossfadein(0.8).crossfadeout(0.8)

# حركة بسيطة للنص (يرتفع قليلاً إلى المنتصف)
txt = txt.set_position(lambda t: ("center", int(height / 2 - 40 - min(t * 15, 20))))

# دمج الخلفية والنص والصوت وتصدير الفيديو
video = CompositeVideoClip([bg, txt]).set_audio(audio)
video.write_videofile(
    "output.mp4",
    fps=24,
    codec="libx264",
    audio_codec="aac"
)
