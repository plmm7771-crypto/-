from moviepy.editor import ColorClip, TextClip, CompositeVideoClip

# إعدادات الفيديو العمودي (تيك توك / يوتيوب شورتس)
width, height = 1080, 1920
duration = 5  # المدة بالثواني

# خلفية الفيديو
bg = ColorClip(size=(width, height), color=(20, 20, 35), duration=duration)

# النص الذي يظهر في منتصف الفيديو
txt = TextClip(
    "Hello from GitHub!\nAuto Video Test",
    fontsize=70,
    color="white",
    font="DejaVu-Sans",
    method="caption",
    size=(width - 120, None),
    align="center"
).set_position("center").set_duration(duration)

# دمج الخلفية والنص وتصدير الفيديو
video = CompositeVideoClip([bg, txt])
video.write_videofile("output.mp4", fps=24, codec="libx264", audio=False)
