"""11/29 수정 요청 폴더(data/수정요청_큐알활동(1129))의 사진을 게임에 넣는다.
사용: python tools/gen_1130.py

- 후2-1(h4-1): 증상별 4단계 사진 16장 → img/{face,arm,chest,leg}-1~4.jpg
  사진 아래 글자 줄(「1. 거울을 봐요」 등)은 게임 화면에 같은 글이 있으므로 잘라 낸다.
  가슴 사진 왼쪽 위 번호표(1.~4.)는 같은 장소의 팔 사진 조각으로 덮는다.
- 후5-2(h5-2): 장소 사진 5장 → img/where-*.jpg
- 중6-2(m-spend): 상품 그림 10장(투명 배경 PNG) → 흰 바탕 img/p01~p10.jpg (번호 = index.html PRODUCTS 순서)
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / 'data' / '수정요청_큐알활동(1129)'
G = ROOT / 'src' / 'games'
KEY = {'얼굴': 'face', '팔': 'arm', '가슴': 'chest', '다리': 'leg'}
SPEND = ['김치찌개', '아이스 커피', '티셔츠', '바지', '버스', '택시 요금', '세제', '휴지', '영화 티켓', '게임기']
WHERE = {'집': 'home', '쇼핑몰': 'mall', '공원': 'park', '식당_카페': 'cafe', '여행지': 'trip'}


def photo_bottom(im):
    """위에서 아래로 내려가다 사진 아래의 흰 줄(사진과 글자 사이 빈칸)이 처음 나오는 곳 = 사진의 아래 끝."""
    a = np.asarray(im.convert('L'), dtype=float)
    h = a.shape[0]
    for y in range(int(h * .6), h):
        if (a[y] > 225).mean() > .95 and a[y].std() < 12:
            return y - 1
    return h


def save(im, rel):
    im.save(G / rel, 'JPEG', quality=86, optimize=True, progressive=True)
    print(rel, im.size)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    src = D / '후2-1_증상별_4단계_사진_16컷'
    arm2 = Image.open(src / '팔_02단계.png').convert('RGB')
    for f in sorted(src.glob('*.png')):
        part, n = f.stem.split('_')
        im = Image.open(f).convert('RGB')
        im = im.crop((0, 0, im.width, photo_bottom(im)))
        if part == '가슴':
            k = im.width / arm2.width
            patch = arm2.crop((0, 0, 110, 100)).resize((round(110 * k), round(100 * k)))
            mask = Image.new('L', patch.size, 0)
            ImageDraw.Draw(mask).rectangle((0, 0, patch.width - 8, patch.height - 8), fill=255)
            im.paste(patch, (0, 0), mask.filter(ImageFilter.GaussianBlur(3)))
            im = im.crop((4, 4, im.width - 4, im.height))   # 가슴 사진만 있는 회색 테두리
        save(im, f'h4-1/img/{KEY[part]}-{int(n[:2])}.jpg')
    for f in (D / '후5-2_장소별_사진_5종').glob('*.png'):
        save(Image.open(f).convert('RGB'), f'h5-2/img/where-{WHERE[f.stem]}.jpg')
    (G / 'm-spend' / 'img').mkdir(parents=True, exist_ok=True)
    for i, name in enumerate(SPEND, 1):
        im = Image.open(D / '중6-2_신규_게임 그림' / '게임 그림' / f'{name}.png').convert('RGBA')
        im = im.crop(im.getbbox())
        side = round(max(im.size) * 1.12)
        bg = Image.new('RGBA', (side, side), (255, 255, 255, 255))
        bg.alpha_composite(im, ((side - im.width) // 2, (side - im.height) // 2))
        bg = bg.convert('RGB').resize((480, 480), Image.LANCZOS)
        save(bg, f'm-spend/img/p{i:02d}.jpg')


if __name__ == '__main__':
    main()
