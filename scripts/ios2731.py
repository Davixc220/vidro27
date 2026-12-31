"""Point the iPhone entry of the decoded APK at iOS 27.3.1 and add Vidro's icon."""
import pathlib
p = next(pathlib.Path(".").glob("smali*/dev/idroid/panel/Device.smali"))
s = p.read_text()
# The iPhone is the first entry of the enum: each first occurrence is its own.
for old, new in [
    ("141-09773-235.dmg.aea", "141-81792-113.dmg.aea"), ("141-10327-223.dmg.aea", "141-80802-107.dmg.aea"),
    ('"141-08824-252.dmg"', '"141-82350-115.dmg"'), ('"27.2.1"', '"27.3.1"'), ('"24B156"', '"24C101"'),
    ("c88fcdd7-5c0b-4f57-81f3-42fc081327fc/iPhone14,7_27.2.1_24B156", "991bb617-e029-4f55-b750-b7481b36af1e/iPhone14,7_27.3.1_24C101"),
    ("0x2a9a05011L", "0x2b16098d8L"), ("0x88cbc5", "0x8bd076"), ("0x90000000L", "0x94000000L"), ("0x1f4000000L", "0x1f8000000L"),
]:
    assert old in s, old
    s = s.replace(old, new, 1)
p.write_text(s)

# Icon: a line that shifts as it crosses a tilted pane (refraction).
def icon(pane, line):
    return f'''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
  <path android:pathData="M43,27L76,33L65,81L32,75Z" android:fillColor="{pane}" android:strokeColor="#F4FAFA" android:strokeWidth="2.5" android:strokeLineJoin="round"/>
  <path android:pathData="M22,60L37,57M39,48L70,42M72,51L87,48" android:strokeColor="{line}" android:strokeWidth="5" android:strokeLineCap="round"/>
</vector>'''
r = pathlib.Path("res/drawable")
(r / "ic_launcher_foreground.xml").write_text(icon("#669FE3E0", "#FFB547"))
(r / "ic_launcher_monochrome.xml").write_text(icon("#00000000", "#FFFFFF"))
c = pathlib.Path("res/values/colors.xml")
c.write_text(c.read_text().replace("#ff0b1530", "#ff0a2a33"))
print("iOS 27.3.1 and icon applied")
