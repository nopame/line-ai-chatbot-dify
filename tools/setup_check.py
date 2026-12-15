"""ตัวช่วยของ prompt ติดตั้ง: จัดการ .env และตรวจ/ตั้งค่าผ่าน API โดยไม่แสดงค่าลับ
ใช้ python3 อย่างเดียว ไม่ต้องติดตั้งอะไรเพิ่ม (Windows / Mac / Linux)

  python3 tools/setup_check.py env              สร้าง/เติม .env จาก .env.example, กันค่าลับหลุด
  python3 tools/setup_check.py openrouter       ตรวจ key, วงเงิน, เครดิต และชื่อ AI_MODEL
  python3 tools/setup_check.py set NAME         อ่านค่าจาก stdin แล้วเขียนลง .env (ไม่แสดงค่า)
  python3 tools/setup_check.py set NAME=VALUE   ค่าที่ไม่ลับ เช่น AI_MODEL
  python3 tools/setup_check.py line-info        ตรวจ LINE token (ชื่อ OA, basic ID)
  python3 tools/setup_check.py line-webhook URL ตั้ง webhook URL แล้วทดสอบ (ลองซ้ำ 3 ครั้ง)

ผลลัพธ์ขึ้นต้นด้วย OK / WARN / FAIL ทีละบรรทัด · ค่าลับแสดงแค่ 4 ตัวท้าย
"""
import json, os, re, subprocess, sys, time, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV = os.path.join(ROOT, '.env')
EXAMPLE = os.path.join(ROOT, '.env.example')
SECRETS = ('OPENROUTER_API_KEY', 'LINE_CHANNEL_SECRET', 'LINE_CHANNEL_ACCESS_TOKEN')


try:
    sys.stdout.reconfigure(encoding='utf-8')  # Windows console
    sys.stdin.reconfigure(encoding='utf-8')
except Exception:
    pass


def say(level, msg):
    print(f'{level} {msg}', flush=True)


def mask(v):
    return f'…{v[-4:]}' if v and len(v) > 8 else '(ว่าง)'


def read_lines(path):
    with open(path, encoding='utf-8') as f:
        return f.read().splitlines()


def parse(lines):
    out = {}
    for l in lines:
        m = re.match(r'\s*([A-Z_][A-Z0-9_]*)\s*=(.*)$', l)
        if m and not l.lstrip().startswith('#'):
            out[m.group(1)] = m.group(2).strip()
    return out


def load_env():
    return parse(read_lines(ENV)) if os.path.exists(ENV) else {}


def write_value(name, value):
    lines = read_lines(ENV) if os.path.exists(ENV) else []
    done = False
    for i, l in enumerate(lines):
        if re.match(rf'\s*{name}\s*=', l) and not l.lstrip().startswith('#'):
            lines[i] = f'{name}={value}'
            done = True
            break
    if not done:
        lines.append(f'{name}={value}')
    with open(ENV, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


def http(method, url, token=None, body=None, timeout=20):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    if token:
        req.add_header('Authorization', f'Bearer {token}')
    if data is not None:
        req.add_header('Content-Type', 'application/json')
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read().decode() or '{}'
            return r.status, json.loads(raw)
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode() or '{}')
        except Exception:
            return e.code, {}
    except Exception as e:
        return 0, {'error': str(e)}


def cmd_env():
    ex = read_lines(EXAMPLE)
    exv = parse(ex)
    if not os.path.exists(ENV):
        with open(ENV, 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n'.join(ex) + '\n')
        say('OK', '.env ยังไม่มี → คัดลอกจาก .env.example แล้ว')
    cur = load_env()
    # ช่องใหม่ใน .env.example ที่ .env เก่ายังไม่มี → เติมค่าเริ่มต้น (ไม่ทับค่าเดิม)
    for k, v in exv.items():
        if k not in cur and k not in SECRETS:
            write_value(k, v)
            say('OK', f'เติมช่องใหม่ {k}={v}')
        elif k not in cur:
            write_value(k, '')
    # ค่าลับที่เผลอกรอกใน .env.example → ย้ายไป .env แล้วล้าง
    moved = []
    for k in SECRETS:
        if exv.get(k):
            if not load_env().get(k):
                write_value(k, exv[k])
            moved.append(k)
    if moved:
        new = []
        for l in ex:
            m = re.match(r'\s*([A-Z_][A-Z0-9_]*)\s*=', l)
            new.append(f'{m.group(1)}=' if m and m.group(1) in moved else l)
        with open(EXAMPLE, 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n'.join(new) + '\n')
        say('WARN', f'พบค่าลับใน .env.example ({", ".join(moved)}) → ย้ายไป .env และล้างใน .env.example แล้ว · ห้ามกรอกค่าลับใน .env.example')
    # .env ต้องไม่ถูก git track
    try:
        r = subprocess.run(['git', 'ls-files', '--error-unmatch', '.env'], cwd=ROOT, capture_output=True)
        if r.returncode == 0:
            say('FAIL', '.env ถูก git track อยู่ → หยุด: ต้อง git rm --cached .env ก่อน (ค่าลับเสี่ยงขึ้น GitHub)')
            return 1
    except FileNotFoundError:
        pass
    cur = load_env()
    for k in SECRETS:
        say('OK' if cur.get(k) else 'WARN', f'{k} {mask(cur.get(k))}')
    for k in ('GOOGLE_EMAIL', 'LINE_OA_NAME', 'BOT_NAME', 'BOT_GENDER', 'AI_MODEL', 'EMBEDDING_MODEL'):
        say('OK', f'{k}={cur.get(k) or "(ว่าง ใช้ค่าเริ่มต้น)"}')
    return 0


def cmd_openrouter():
    env = load_env()
    key = env.get('OPENROUTER_API_KEY')
    if not key:
        say('FAIL', 'ไม่มี OPENROUTER_API_KEY ใน .env → ให้ผู้ใช้วางใน .env เอง (ห้ามวางในแชท)')
        return 1
    st, j = http('GET', 'https://openrouter.ai/api/v1/key', key)
    if st != 200:
        say('FAIL', f'key ใช้ไม่ได้ (HTTP {st}) {mask(key)}')
        return 1
    d = j.get('data', {})
    lim, rem = d.get('limit'), d.get('limit_remaining')
    say('OK', f'key ใช้ได้ {mask(key)} · วงเงิน {lim if lim is not None else "ไม่จำกัด"} · เหลือ {rem if rem is not None else "-"} USD')
    if rem is not None and rem < 0.5:
        say('WARN', 'วงเงิน key เหลือน้อยกว่า 0.5 USD')
    st, j = http('GET', 'https://openrouter.ai/api/v1/credits', key)
    if st == 200:
        c = j.get('data', {})
        left = (c.get('total_credits') or 0) - (c.get('total_usage') or 0)
        say('OK' if left >= 0.5 else 'WARN', f'เครดิตบัญชีเหลือ ~{left:.2f} USD')
    model = env.get('AI_MODEL') or 'openai/gpt-6-luna'
    st, j = http('GET', 'https://openrouter.ai/api/v1/models')
    ids = {m.get('id') for m in j.get('data', [])} if st == 200 else set()
    if not ids:
        say('WARN', 'อ่านรายการรุ่นไม่ได้ ข้ามการตรวจชื่อรุ่น')
    elif model in ids:
        say('OK', f'AI_MODEL {model} มีใน OpenRouter')
    else:
        say('FAIL', f'AI_MODEL {model} ไม่มีใน OpenRouter → แก้ AI_MODEL ใน .env')
        return 1
    return 0


def cmd_set(arg):
    if '=' in arg:
        name, value = arg.split('=', 1)
        write_value(name.strip(), value.strip())
        say('OK', f'{name.strip()}={value.strip()}')
    else:
        value = sys.stdin.read().strip()
        if not value:
            say('FAIL', f'ไม่ได้รับค่า {arg}')
            return 1
        if arg == 'LINE_CHANNEL_SECRET' and len(value) != 32:
            say('FAIL', f'{arg} ต้องยาว 32 ตัวอักษร (ได้ {len(value)}) → น่าจะคัดลอกผิดค่า ไม่ได้บันทึก')
            return 1
        if arg == 'LINE_CHANNEL_ACCESS_TOKEN' and len(value) < 100:
            say('FAIL', f'{arg} ต้องยาวกว่า 100 ตัวอักษร (ได้ {len(value)}) → ถ้าได้ 32 คือ Channel secret ไม่ได้บันทึก')
            return 1
        write_value(arg, value)
        say('OK', f'{arg} {mask(value)} บันทึกลง .env แล้ว')
    return 0


def cmd_line_info():
    tok = load_env().get('LINE_CHANNEL_ACCESS_TOKEN')
    if not tok:
        say('FAIL', 'ไม่มี LINE_CHANNEL_ACCESS_TOKEN ใน .env')
        return 1
    st, j = http('GET', 'https://api.line.me/v2/bot/info', tok)
    if st != 200:
        say('FAIL', f'LINE token ใช้ไม่ได้ (HTTP {st})')
        return 1
    say('OK', f'LINE OA {j.get("displayName")} · {j.get("basicId")}')
    return 0


def cmd_line_webhook(url):
    tok = load_env().get('LINE_CHANNEL_ACCESS_TOKEN')
    if not tok:
        say('FAIL', 'ไม่มี LINE_CHANNEL_ACCESS_TOKEN ใน .env')
        return 1
    st, j = http('GET', 'https://api.line.me/v2/bot/channel/webhook/endpoint', tok)
    old = j.get('endpoint') if st == 200 else None
    if old and old != url:
        say('WARN', f'webhook เดิมเป็น {old} → เปลี่ยนเป็น URL ใหม่')
    st, j = http('PUT', 'https://api.line.me/v2/bot/channel/webhook/endpoint', tok, {'endpoint': url})
    if st != 200:
        say('FAIL', f'ตั้ง webhook ไม่ได้ (HTTP {st}) {j}')
        return 1
    say('OK', 'ตั้ง webhook URL แล้ว')
    for i in range(1, 4):
        st, j = http('POST', 'https://api.line.me/v2/bot/channel/webhook/test', tok, {'endpoint': url}, timeout=30)
        if st == 200 and j.get('success'):
            say('OK', f'ทดสอบ webhook ผ่าน (ครั้งที่ {i})')
            return 0
        say('WARN', f'ทดสอบ webhook ครั้งที่ {i} ไม่ผ่าน: {j.get("reason") or j.get("detail") or st}')
        time.sleep(5)
    say('FAIL', 'ทดสอบ webhook ไม่ผ่าน 3 ครั้ง → ตรวจ endpoint เปิด, แอป Publish, secret/token ถูก')
    return 1


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    c = a[0]
    if c == 'env':
        return cmd_env()
    if c == 'openrouter':
        return cmd_openrouter()
    if c == 'set' and len(a) == 2:
        return cmd_set(a[1])
    if c == 'line-info':
        return cmd_line_info()
    if c == 'line-webhook' and len(a) == 2:
        return cmd_line_webhook(a[1])
    sys.exit(__doc__)


if __name__ == '__main__':
    sys.exit(main() or 0)
