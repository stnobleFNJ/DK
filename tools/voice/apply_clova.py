"""클로바더빙에서 받은 '개별 문단 파일' zip 을 게임 음성으로 넣는다.
  src/voice/c/<열쇠>.mp3   받은 파일 그대로(다시 인코딩·편집하지 않는다. 클로바더빙 이용 조건)
  src/voice/c/<게임>.json  그 게임에서 클로바 음성을 쓸 열쇠 목록 (game.js 가 a/ 보다 먼저 쓴다)
사용: python tools/voice/apply_clova.py <게임|all> <순서.tsv> <받은.zip>
  all: 여러 게임 문장을 한 프로젝트에 넣었을 때. 넣은 뒤 lines.json 의 모든 게임 목록을 c/ 에 있는 파일 기준으로 다시 만든다
  순서.tsv: 클로바더빙에 넣은 순서대로 '열쇠<TAB>역할<TAB>넣은 글' 한 줄씩. zip 안 파일은 01_, 02_ … 번호 순.
  받은 파일 수와 줄 수가 다르면 아무것도 넣지 않는다."""
import json, re, sys, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; C = ROOT / 'src' / 'voice' / 'c'

def main():
    game, tsv, zp = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    rows = [l.split('\t') for l in tsv.read_text(encoding='utf-8').splitlines() if l.strip()]
    z = zipfile.ZipFile(zp)
    mp3 = sorted((i for i in z.infolist() if i.filename.lower().endswith('.mp3')), key=lambda i: int(re.match(r'\D*(\d+)', i.filename.split('/')[-1])[1]))
    if len(mp3) != len(rows): sys.exit(f'파일 {len(mp3)}개, 문장 {len(rows)}줄 — 수가 달라 멈춤')
    norm = lambda x: re.sub(r'[^0-9A-Za-z가-힣]', '', x)
    name = lambda i: i.filename if i.flag_bits & 0x800 else i.filename.encode('cp437').decode('utf-8', 'replace')
    bad = [n for n, ((k, r, t), i) in enumerate(zip(rows, mp3), 1) if not (lambda a, b: a[:15] == b[:15] or (len(a) < 15 and b.startswith(a)))(norm(re.sub(r'^\d+_', '', name(i).split('/')[-1])[:-4]), norm(t))]
    if bad: sys.exit(f'파일 이름과 문장이 다른 줄 {len(bad)}개(처음 {bad[:5]}) — 멈춤')
    C.mkdir(parents=True, exist_ok=True)
    for (k, r, t), i in zip(rows, mp3): (C / f'{k}.mp3').write_bytes(z.read(i))
    if game == 'all':
        L = json.loads((ROOT / 'tools' / 'voice' / 'lines.json').read_text(encoding='utf-8')); have = {p.stem for p in C.glob('*.mp3')}
        for g, d in L.items():
            ks = sorted(k for k in d if k in have)
            if ks: (C / f'{g}.json').write_text(json.dumps(ks), encoding='utf-8')
        print('all', len(rows), '개 넣음, 게임 목록', sum(1 for g in L if (C / f'{g}.json').exists()), '개 →', C); return
    lf = C / f'{game}.json'; old = set(json.loads(lf.read_text(encoding='utf-8'))) if lf.exists() else set()
    lf.write_text(json.dumps(sorted(old | {k for k, r, t in rows})), encoding='utf-8')
    print(game, len(rows), '개 넣음 →', C)

if __name__ == '__main__': main()
