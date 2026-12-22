"""12/22 전달 영상 — 웹용으로 줄여 게임 폴더에 넣는다.
사용: python tools/gen_videos_1222.py   (ffmpeg 필요)

원본: data/1222_전달자료/영상/
- 중3-2/*.mp4 (8개, 1920x1080, 12/13 새 판) → src/games/m-disease/video/<키>.mp4, 표지 img/<키>.jpg
- 중3-1_건강뉴스.mp4 → m-news, 성호 씨의 일상위기 대처.mp4 → h-crisis,
  후3-1_은주씨 신탁.mp4 → h-protect, 후3-2_성호씨 재산 관리.mp4 → h-manage, 후5-2_미경씨 추억.mp4 → h-memory
모두 1280x720, H.264 CRF 26 + AAC 96k, +faststart(다 받기 전에 바로 재생). 표지: poster.jpg
"""
import subprocess
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'data' / '1222_전달자료' / '영상'
G = ROOT / 'src' / 'games'
DIS = {'뇌졸증': 'stroke', '심근경색': 'mi', '협심증': 'angina', '고혈압': 'bp', '당뇨병': 'diabetes',
       '이상지질혈증': 'lipid', '폐결핵': 'tb', 'B형간염': 'hepb'}
ONE = [('중3-1_건강뉴스.mp4', 'm-news', 4), ('성호 씨의 일상위기 대처.mp4', 'h-crisis', 4),
       ('후3-1_은주씨 신탁.mp4', 'h-protect', 4), ('후3-2_성호씨 재산 관리.mp4', 'h-manage', 4),
       ('후5-2_미경씨 추억.mp4', 'h-memory', 4)]


def find(folder, name):
    """이름을 NFC로 맞춰 찾는다(맥에서 압축한 파일은 한글 자모가 풀려 있다)"""
    n = unicodedata.normalize('NFC', name)
    return next(f for f in folder.iterdir() if unicodedata.normalize('NFC', f.name) == n)


def run(*a):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *map(str, a)], check=True)


def web(src, out):
    run('-i', src, '-vf', 'scale=1280:720', '-c:v', 'libx264', '-preset', 'slow', '-crf', '26',
        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', out)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    d = G / 'm-disease'
    for name, key in DIS.items():
        f = find(SRC / '중3-2', f'{name}.mp4')
        web(f, d / 'video' / f'{key}.mp4')
        run('-ss', '4', '-i', f, '-frames:v', '1', '-vf', 'scale=640:-2', '-q:v', '4', d / 'img' / f'{key}.jpg')
        print(name, '->', key, (d / 'video' / f'{key}.mp4').stat().st_size // 1024, 'KB', flush=True)
    for src, folder, at in ONE:
        out = G / folder
        f = find(SRC, src)
        web(f, out / 'video.mp4')
        run('-ss', str(at), '-i', f, '-frames:v', '1', '-vf', 'scale=960:-2', '-q:v', '4', out / 'poster.jpg')
        print(src, '->', folder, (out / 'video.mp4').stat().st_size // 1024, 'KB', flush=True)


if __name__ == '__main__':
    main()
