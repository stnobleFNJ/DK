"""12/02 영상 QR 요청 — 영상을 웹용으로 바꿔 게임 폴더에 넣는다.
사용: python tools/gen_videos_1202.py   (ffmpeg 필요)

원본: data/영상_큐알 요청(1202)/
- 문진표질병/*.mp4 (8개, 1280x720 H.264) → src/games/m-disease/video/<키>.mp4
  화질은 그대로 두고 재생 정보만 파일 앞으로 옮긴다(+faststart: 다 받기 전에 바로 재생).
  표지 그림: 영상 앞부분 한 장 → img/<키>.jpg
- 후3-1 영상.mp4 → src/games/h-protect/video.mp4, 후3-2 영상.mp4 → src/games/h-manage/video.mp4
  1282x720(폭이 짝수가 아님) → 1280x720, H.264 CRF 26 + AAC 96k로 줄이고 +faststart. 표지: poster.jpg
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'data' / '영상_큐알 요청(1202)'
G = ROOT / 'src' / 'games'
DIS = {'뇌졸중': 'stroke', '심근경색': 'mi', '협심증': 'angina', '고혈압': 'bp', '당뇨병': 'diabetes',
       '이상지질혈증': 'lipid', '폐결핵': 'tb', 'B형간염': 'hepb'}


def run(*a):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *map(str, a)], check=True)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    d = G / 'm-disease'
    (d / 'video').mkdir(parents=True, exist_ok=True)
    (d / 'img').mkdir(parents=True, exist_ok=True)
    for name, key in DIS.items():
        f = SRC / '문진표질병' / f'{name}.mp4'
        run('-i', f, '-c', 'copy', '-movflags', '+faststart', d / 'video' / f'{key}.mp4')
        run('-ss', '4', '-i', f, '-frames:v', '1', '-vf', 'scale=640:-2', '-q:v', '4', d / 'img' / f'{key}.jpg')
        print(name, '->', key)
    for src, folder, at in (('후3-1 영상.mp4', 'h-protect', 3), ('후3-2 영상.mp4', 'h-manage', 3)):
        out = G / folder
        out.mkdir(parents=True, exist_ok=True)
        run('-i', SRC / src, '-vf', 'scale=1280:720', '-c:v', 'libx264', '-preset', 'slow', '-crf', '26',
            '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', out / 'video.mp4')
        run('-ss', str(at), '-i', SRC / src, '-frames:v', '1', '-vf', 'scale=960:-2', '-q:v', '4', out / 'poster.jpg')
        print(src, '->', folder, (out / 'video.mp4').stat().st_size // 1024, 'KB')


if __name__ == '__main__':
    main()
