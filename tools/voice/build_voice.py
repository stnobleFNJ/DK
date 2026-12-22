"""lines.json 의 문장을 AI 음성(Supertonic 3, 수퍼톤)으로 만들어 src/voice/ 에 넣는다.
  src/voice/a/<열쇠>.mp3  음성 (열쇠 = 목소리 역할+문장. game.js의 DK.voice.key와 같다)
  src/voice/<게임>.json   그 게임에서 쓸 수 있는 열쇠 목록
이미 있는 파일은 건너뛴다. 이 PC에서만 만들며 문장을 밖으로 보내지 않는다.
준비: pip install supertonic faster-whisper   /  사용: python tools/voice/build_voice.py [--check] [--prune]
  --check: 음성 인식으로 글자대로 읽었는지 검사하고, 틀리면 다시 만든다(가장 잘 읽은 것을 남긴다). 결과 tools/voice/check.json
  --prune: 이제 안 쓰는 음성을 지운다
모델 사용 조건(OpenRAIL-M): AI 음성임을 밝혀야 한다 → 게임 아래쪽 안내 글(game.js DKU)."""
import difflib, hashlib, json, re, subprocess, sys, unicodedata
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent; ROOT = HERE.parents[1]; OUT = ROOT / 'src' / 'voice'; A = OUT / 'a'
SR = 44100
# 역할: (목소리, 빠르기). 목소리 F1~F5 여자, M1~M5 남자. 바꾸면 src/voice/a 를 지우고 다시 만든다
ROLES = {'': ('F5', .95), 'n': ('F5', .95), 'a': ('F4', 1.0), 'd': ('M4', .97), 'p': ('M3', 1.0), 'u': ('F3', 1.12)}

# ── 숫자·영어를 한글로 ──
DG = '영일이삼사오육칠팔구'
def sino(n):
    if n == 0: return '영'
    out = ''; unit = ['', '만 ', '억 ']; i = 0
    while n:
        n, r = divmod(n, 10000); s = ''
        for j, u in enumerate(['', '십', '백', '천']):
            d = r // 10 ** j % 10
            if d: s = ('' if d == 1 and j else DG[d]) + u + s
        if r: out = ('' if i == 1 and s == '일' else s) + unit[i] + out
        i += 1
    return out.strip()
N1 = ['', '한', '두', '세', '네', '다섯', '여섯', '일곱', '여덟', '아홉']; N10 = ['', '열', '스물', '서른', '마흔', '쉰', '예순', '일흔', '여든', '아흔']
def native(n):
    if not 0 < n < 100: return sino(n)
    return '스무' if n == 20 else N10[n // 10] + N1[n % 10]
COUNTER = r'(개월|개|명|칸|번째|시간|시|살|장|가지|마리|곳|달|잔|켤레|권|문제|사람|군데|알|숟가락|컵|쪽지|송이|바퀴|걸음|끼|번)'
WORDS = {'ROOM': '룸', 'cm': '센티미터', 'kg': '킬로그램', 'BMI': '비엠아이', 'TV': '티비', 'QR': '큐알', 'PC': '피시', 'SNS': '에스엔에스', 'OTT': '오티티', 'CCTV': '씨씨티비', 'X-ray': '엑스레이', 'GB': '기가', 'KTX': '케이티엑스', 'ATM': '에이티엠'}
def speakable(s):
    s = re.sub(r'(20\d\d)-0?(\d+)-0?(\d+)', r'\1년 \2월 \3일', s); s = s.replace('OO지방', '어느 지방').replace('A 요금제', '에이 요금제').replace('B 요금제', '비 요금제').replace('B형', '비형')
    s = re.sub(r'정답은 O\((.*?)\)', r'정답은 오, \1', s); s = re.sub(r'정답은 X\((.*?)\)', r'정답은 엑스, \1', s)
    s = re.sub(r'(\d),(?=\d{3})', r'\1', s)
    s = re.sub(r'\b(\d{2,4})-(\d{3,4})(-\d{4})?\b', lambda m: ' '.join(''.join('공일이삼사오육칠팔구'[int(c)] for c in p) for p in m[0].split('-')), s)
    s = re.sub(r'\b(119|112|110|114|129|182|1588|1577)(?!\d|원|번째)', lambda m: ''.join('공일이삼사오육칠팔구'[int(c)] for c in m[1]), s)
    s = re.sub(r'(\d)\s*~\s*(\d)', r'\1에서 \2', s)
    s = re.sub(r'(\d+)\.(\d+)', lambda m: sino(int(m[1])) + ' 점 ' + ''.join(DG[int(c)] for c in m[2]), s)
    s = re.sub(r'(\d+):(\d\d)', lambda m: native(int(m[1])) + ' 시' + (' ' + sino(int(m[2])) + ' 분' if int(m[2]) else ''), s)
    s = re.sub(r'(\d+)번 (사람|칸|문제)', lambda m: sino(int(m[1])) + '번 ' + m[2], s); s = re.sub(r'(\d+)번(?=,|\.|$)', lambda m: sino(int(m[1])) + '번', s)
    s = re.sub(r'(\d+)월', lambda m: {6: '유', 10: '시'}.get(int(m[1]), sino(int(m[1]))) + '월', s) if '개월' not in s else s
    s = re.sub(r'(\d+)개월', lambda m: sino(int(m[1])) + '개월', s)
    s = re.sub(r'(\d+)\s?' + COUNTER, lambda m: native(int(m[1])) + ' ' + m[2] if m[2] != '번째' else ('첫' if m[1] == '1' else native(int(m[1]))) + ' 번째', s)
    s = re.sub(r'(\d+)\s?(만)?\s?(원|%)', lambda m: sino(int(m[1]) * (10000 if m[2] else 1)) + (' 퍼센트' if m[3] == '%' else ' 원'), s)
    s = re.sub(r'\d+', lambda m: sino(int(m[0])), s)
    for k, v in WORDS.items(): s = re.sub(r'(?<![A-Za-z])' + re.escape(k) + r'(?![A-Za-z])', v, s)
    s = re.sub(r'\s*\(([^)]*)\)', r', \1,', s); s = re.sub(r'[~:]', ', ', s); s = re.sub(r'\s*,[\s,]*', ', ', s); s = re.sub(r',\s*(?=[.!?]|$)', '', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s if re.search(r'[.!?]$', s) else s + '.'

def speech_key(x): return unicodedata.normalize('NFD', re.sub('[^가-힣]', '', x))
def score(a, b): return difflib.SequenceMatcher(None, speech_key(a), speech_key(b), autojunk=False).ratio()

def main():
    lines = json.loads((HERE / 'lines.json').read_text(encoding='utf-8'))
    todo = {k: v for g in lines.values() for k, v in g.items()}
    if '--dry' in sys.argv:
        for k, (t, r) in sorted(todo.items(), key=lambda x: x[1]):
            s = speakable(t)
            if re.search('[A-Za-z0-9]', t): print(t, '→', s)
        return
    from supertonic import TTS
    tts = TTS(auto_download=True); styles = {v: tts.get_voice_style(voice_name=v) for v in {x[0] for x in ROLES.values()}}
    asr = None
    if '--check' in sys.argv:
        import glob, os, site
        for d in glob.glob(site.getsitepackages()[-1] + '/nvidia/*/bin'): os.add_dll_directory(d); os.environ['PATH'] = d + ';' + os.environ['PATH']
        from faster_whisper import WhisperModel
        try:   # GPU가 실제로 도는지 한 번 시험(라이브러리가 없으면 쓸 때 실패한다) → 안 되면 CPU
            asr = WhisperModel('small', device='cuda', compute_type='int8_float16'); list(asr.transcribe(np.zeros(16000, np.float32), language='ko')[0])
        except Exception: asr = WhisperModel('small', device='cpu', compute_type='int8')
    A.mkdir(parents=True, exist_ok=True); cf = HERE / 'check.json'; chk = json.loads(cf.read_text(encoding='utf-8')) if cf.exists() else {}
    def synth(k, t, r, take):
        v, sp = ROLES[r]; np.random.seed(int(hashlib.md5(f'{k}{take}'.encode()).hexdigest()[:8], 16))
        w, _ = tts.synthesize(speakable(t), voice_style=styles[v], lang='ko', speed=sp * (1, 1, .95, .9)[take], total_steps=(10, 10, 16, 16)[take])
        w = np.asarray(w, dtype=np.float32).reshape(-1)
        loud = np.where(np.abs(w) > max(.01, np.abs(w).max() * .02))[0]
        if len(loud): w = w[max(0, loud[0] - int(.06 * SR)):loud[-1] + int(.12 * SR)]
        rms = np.sqrt(np.mean(w[np.abs(w) > .02] ** 2)) if np.any(np.abs(w) > .02) else 1
        w = w * (.11 / rms); pk = np.abs(w).max(); return w * min(1, .95 / pk)
    def hear(w):
        n = int(len(w) * 16000 / SR); x = np.interp(np.linspace(0, len(w), n, endpoint=False), np.arange(len(w)), w).astype(np.float32)
        seg, _ = asr.transcribe(x, language='ko', beam_size=1, condition_on_previous_text=False); return ' '.join(s.text for s in seg)
    n = 0
    for k, (t, r) in sorted(todo.items(), key=lambda x: x[1]):
        f = A / (k + '.mp3')
        if f.exists() and (not asr or k in chk): continue
        best = None
        for take in range(4 if asr else 1):
            w = synth(k, t, r, take); h = hear(w) if asr else ''; sc = score(speakable(t), speakable(h) if h else '') if asr else 1
            if best is None or sc > best[0]: best = (sc, w, h)
            if sc >= .88: break
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ar', '24000', '-b:a', '48k', str(f)], input=best[1].astype('<f4').tobytes(), check=True)
        if asr: chk[k] = [round(best[0], 2), t, r, best[2]]
        n += 1
        if n % 100 == 0: print(n, flush=True); cf.write_text(json.dumps(chk, ensure_ascii=False, indent=0), encoding='utf-8')
    if asr: cf.write_text(json.dumps({k: v for k, v in chk.items() if k in todo}, ensure_ascii=False, indent=0), encoding='utf-8')
    for g, d in lines.items(): (OUT / f'{g}.json').write_text(json.dumps(sorted(k for k in d if (A / (k + '.mp3')).exists() and chk.get(k, [1])[0] >= .5)), encoding='utf-8')
    if '--prune' in sys.argv:
        for f in A.glob('*.mp3'):
            if f.stem not in todo: f.unlink()
    fs = list(A.glob('*.mp3')); print('만듦', n, '· 모두', len(fs), '개', round(sum(f.stat().st_size for f in fs) / 1e6, 1), 'MB')

if __name__ == '__main__': main()
