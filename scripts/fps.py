"""Let Auto refresh follow the screen: iDroid caps it at 60 Hz on low RAM, 720p or mid-range devices."""
import pathlib, re
p = next(pathlib.Path(".").glob("smali*/dev/idroid/panel/Gpu.smali"))
s, n = re.subn(r"(?ms)^(\.method [^\n]*capsAutoRefreshTo60\([^\n]*\)Z\n).*?^\.end method",
               r"\1    .locals 1\n\n    const/4 v0, 0x0\n\n    return v0\n.end method", p.read_text())
assert n, "cap not found"
p.write_text(s)
print("60 Hz cap removed:", n)
