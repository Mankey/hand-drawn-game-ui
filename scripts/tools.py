# tools.py - finds the programs this skill needs. Set BLENDER_PATH, FFMPEG_PATH or BROWSER_PATH if yours live somewhere unusual.
import glob
import os
import shutil
import sys

P = os.environ.get
WIN = sys.platform == 'win32'


def newest(*patterns):
    hits = [f for p in patterns if p for f in glob.glob(p)]
    return max(hits, key=lambda f: [int(x) if x.isdigit() else 0 for x in os.path.dirname(f).replace('.', ' ').split()]) if hits else None


def blender():
    return P('BLENDER_PATH') or shutil.which('blender') or newest(
        r'C:\Program Files\Blender Foundation\Blender *\blender.exe', os.path.join(P('ProgramFiles(x86)', ''), r'Steam\steamapps\common\Blender\blender.exe') if WIN else None,
        '/Applications/Blender.app/Contents/MacOS/Blender', '/snap/bin/blender')


def ffmpeg():
    return P('FFMPEG_PATH') or shutil.which('ffmpeg') or (newest(os.path.join(P('LOCALAPPDATA', ''), r'Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin\ffmpeg.exe'), r'C:\ffmpeg\bin\ffmpeg.exe') if WIN else None)


def browser():
    if P('BROWSER_PATH'):
        return P('BROWSER_PATH')
    for n in ('google-chrome', 'chromium', 'chromium-browser', 'microsoft-edge'):
        if shutil.which(n):
            return shutil.which(n)
    return newest(*[os.path.join(P(r, ''), x) for r in ('ProgramFiles(x86)', 'ProgramFiles', 'LOCALAPPDATA') for x in (r'Microsoft\Edge\Application\msedge.exe', r'Google\Chrome\Application\chrome.exe')]) if WIN else \
        newest('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge')
