from pathlib import Path
from PIL import Image
# Use the existing artwork for all launcher resource densities.
root=Path('android/app/src/main/res')
for folder,size in [('mdpi',48),('hdpi',72),('xhdpi',96),('xxhdpi',144),('xxxhdpi',192)]:
    for name in ['ic_launcher','ic_launcher_round']:
        p=root/('mipmap-'+folder)/(name+'.png')
        if p.parent.exists(): Image.open('icon512.png').resize((size,size),Image.Resampling.LANCZOS).save(p)
for p in root.glob('mipmap-anydpi*/ic_launcher*.xml'): p.unlink()
p=Path('android/app/build.gradle');s=p.read_text().replace('versionCode 1','versionCode 17').replace('versionName "1.0"','versionName "1.7"');p.write_text(s)

# Keep system bars outside the WebView on Android 15 (target SDK 35).
p=Path("android/app/src/main/res/values/styles.xml")
s=p.read_text();s=s.replace("</style>", '<item name="android:windowOptOutEdgeToEdgeEnforcement">true</item></style>');p.write_text(s)
