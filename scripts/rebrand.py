import pathlib, re
NEW = "app.vidro27"
NAME = "Vidro 27"

def edit(path, pairs):
    p = pathlib.Path(path); s = p.read_text()
    for old, new, n in pairs:
        assert s.count(old) == n, (path, old, s.count(old), n)
        s = s.replace(old, new)
    p.write_text(s)

# Manifest: a package of its own (iDroid stays installed beside it); classes keep their Java package.
p = pathlib.Path("AndroidManifest.xml"); m = p.read_text()
assert m.count('package="dev.idroid.panel"') == 1
m = m.replace('package="dev.idroid.panel"', 'package="%s"' % NEW)
m, n = re.subn(r'(android:(?:name|targetActivity|parentActivityName))="\.', r'\1="dev.idroid.panel.', m)
print("relative class names made full:", n)
for s in ["logs", "privilege", "shizuku", "files", "settings"]:
    old = '"dev.idroid.panel.%s"' % s
    assert old in m, old
    m = m.replace(old, '"%s.%s"' % (NEW, s))
assert m.count('android:label="iDroid"') == 1
m = m.replace('android:label="iDroid"', 'android:label="%s"' % NAME)
assert "dev.idroid.panel." in m and not re.search(r'"dev\.idroid\.panel\.(logs|privilege|shizuku|files|settings)"', m)
p.write_text(m)

edit("res/xml/shortcuts.xml", [('android:targetPackage="dev.idroid.panel"', 'android:targetPackage="%s"' % NEW, 1)])

# Android-side identifiers in the code (authorities, actions, socket names, our own package name).
# Guest-side names (dev.idroid.install, dev.idroid.clip, iDroidInbox...) stay.
ids = ["files", "privilege", "logs", "download.PAUSE", "download.START", "download.CLEAN", "setup.GPU",
       "setup.FIRMWARE", "MAC_RESTARTED", "INSTALL", "GUEST_QUICK_ACTIONS"]
counts = {}
for f in pathlib.Path("smali").rglob("*.smali"):
    s = f.read_text(); o = s
    for i in ids:
        old = '"dev.idroid.panel.%s"' % i
        counts[i] = counts.get(i, 0) + s.count(old); s = s.replace(old, '"%s.%s"' % (NEW, i))
    for old, new in [('"dev.idroid.panel"', '"%s"' % NEW),
                     ('"@dev.idroid.panel.gpu."', '"@%s.gpu."' % NEW),
                     ('"@dev.idroid.panel.gpu-probe."', '"@%s.gpu-probe."' % NEW)]:
        counts[old] = counts.get(old, 0) + s.count(old); s = s.replace(old, new)
    # Reports about a modified build do not belong in iDroid's tracker.
    for old in ['"https://github.com/tiann/iDroid/issues/new/choose"', '"https://github.com/tiann/iDroid/issues/new"']:
        counts[old] = counts.get(old, 0) + s.count(old); s = s.replace(old, '"https://github.com/tiann/iDroid"')
    if s != o: f.write_text(s)
for k, v in counts.items():
    assert v > 0, k
print("identifiers renamed:", sum(counts.values()))

# The interface's own name (credits to iDroid stay).
p = pathlib.Path("res/values/strings.xml"); s = p.read_text()
def string(key, value):
    global s
    s2, n = re.subn(r'(<string name="%s">)(.*?)(</string>)' % key, lambda g: g.group(1) + value + g.group(3), s, flags=re.S)
    assert n == 1, key; s = s2
keep = {"about_trademark"}
about = re.search(r'<string name="about_body">"?(.*?)"?</string>', s, re.S).group(1)
string("about_body", '"Vidro 27 é uma versão modificada do iDroid (tiann, GPL-3.0) para o iOS 27.3.1. ' + about.replace("iDroid", "It", 1) + '"')
def swap(g):
    return g.group(0) if g.group(1) in keep | {"about_body"} else g.group(0).replace("iDroid Assistant", "\0A").replace("iDroid", NAME).replace("\0A", "iDroid Assistant")
s, n = re.subn(r'<string name="([^"]+)">.*?</string>', swap, s, flags=re.S)
p.write_text(s)
print("strings:", n)

# Our own icon.
vec = '''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
    <path android:pathData="M44,30h20a14,14 0,0 1,14 14v20a14,14 0,0 1,-14 14h-20a14,14 0,0 1,-14 -14v-20a14,14 0,0 1,14 -14z" android:fillColor="%s" android:strokeColor="#F5F5F7" android:strokeWidth="3"/>
    <path android:pathData="M54,42a12,12 0,1 1,-0.1 0z" android:fillColor="%s"/>
    <path android:pathData="M36,46C38,39 41,37 47,36" android:strokeColor="#FFFFFF" android:strokeWidth="3.5" android:strokeLineCap="round"/>
</vector>
'''
pathlib.Path("res/drawable/ic_launcher_foreground.xml").write_text(vec % ("#338FB8FF", "#B37FD6FF"))
pathlib.Path("res/drawable/ic_launcher_monochrome.xml").write_text(vec % ("#00000000", "#FFFFFF"))
edit("res/values/colors.xml", [('<color name="ic_launcher_background">#ff000000</color>', '<color name="ic_launcher_background">#ff0b1530</color>', 1)])
p=pathlib.Path("apktool.yml"); s,n=re.subn(r"versionName: \S+", "versionName: 0.14.0-vidro.1", p.read_text()); assert n==1; p.write_text(s)
print("done")
