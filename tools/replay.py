"""開発用：アプリの「報告用にコピー」で貼られた記録を、手元で1手ずつ再生する。

使い方（リポジトリの一番上で）:
  python3 tools/replay.py 記録.txt            # 選んだ手の一覧と、最後の盤面
  python3 tools/replay.py 記録.txt --at 12    # 12手目を選ぶ直前の盤面と出来事
  python3 tools/replay.py 記録.txt --log      # 出来事を全部
記録.txt は貼られた文をそのまま保存したもの（TITAN1: で始まる再現コードの行があればよい）。
"""
import sys, os, re, json, base64, shutil, tempfile, argparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def decode(text):
    m = re.search(r'TITAN1:([A-Za-z0-9+/=]+)', text)
    if not m:
        sys.exit('再現コード（TITAN1:…）が見つかりません')
    return json.loads(base64.b64decode(m.group(1)).decode('utf-8'))


def load_play():
    d = tempfile.mkdtemp(prefix='titan_sim_')
    for f in os.listdir(os.path.join(ROOT, 'py')):
        if f.endswith('.txt'):
            name = 'numpy.py' if f == 'mininp.txt' else f[:-4] + '.py'
            shutil.copy(os.path.join(ROOT, 'py', f), os.path.join(d, name))
    sys.path.insert(0, d)
    import play
    return play


def board(st):
    out = []
    for i, who in ((0, 'あなた'), (1, 'CPU')):
        p = st['P'][i]
        mon = lambda m: '裏側' if m.get('hidden') else f"{m['n']}({'攻' if m['pos'] == 'ATK' else '守'} {m.get('v', {}).get('ATK', m.get('a'))}/{m.get('v', {}).get('DEF', m.get('df'))})"
        hand = p['hand'] if isinstance(p['hand'], int) else '、'.join(c['n'] for c in p['hand'])
        out.append(f"{who}: 点{p['pos']}/3 山札{p['deck']} サイド{p.get('side', 0)} 手札[{hand}]")
        out.append(f"  モンスター: {'、'.join(mon(m) for m in p['mz']) or 'なし'}" + (f" EX: {mon(p['ez'])}" if p['ez'] else ''))
        sts = ['伏せ' if c.get('hidden') else c['n'] + ('(ギア%d)' % c['gc'] if 'gc' in c else '') for c in p['st']]
        out.append(f"  魔法・罠: {'、'.join(sts) or 'なし'}")
        out.append(f"  墓地{len(p['gy'])} 凱旋{len(p['tri'])} 除外{len(p['ban'])}")
    return '\n'.join(out)


def ev_line(e):
    if e.get('cls') == 'cmp':
        c = e['cmp']['sums']
        return f"【比較】あなた 攻{c[0][0]}/守{c[0][1]}  CPU 攻{c[1][0]}/守{c[1][1]}"
    return {0: 'あなた：', 1: 'CPU：'}.get(e['who'], '') + e['text']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('file')
    ap.add_argument('--at', type=int, help='この手を選ぶ直前で止める（0から数える）')
    ap.add_argument('--log', action='store_true', help='出来事を全部出す')
    a = ap.parse_args()
    code = decode(open(a.file, encoding='utf-8').read())
    print(f"版 {code['v']}  デッキ {code['d']} 対 {code['o']}  先攻 {code['f']}  シード {code['s']}  選んだ手 {len(code['c'])}")
    play = load_play()
    ch = code['c']
    n = len(ch) if a.at is None else a.at
    run = lambda k: json.loads(play.run(code['s'], ch[:k], code['d'], code['o'], code['f']))
    print('\n―― 選んだ手 ――')
    for k in range(n):
        q = run(k)['q']
        if q is None:
            print(f'{k}: （対戦は終わっています）'); break
        lab = ch[k]
        for o in q.get('options') or []:
            if o.get('k') == ch[k]:
                lab = o.get('t', lab)
        print(f"{k}: T{run(k)['state']['turn']} {q.get('prompt', q['kind'])[:40]} → {lab}")
    out = run(n)
    print(f"\n―― {'最後' if a.at is None else str(n) + '手目の直前'}の盤面（ターン{out['state']['turn']}・{out['state']['phase']}）――")
    print(board(out['state']))
    if out['q']:
        print(f"聞かれていること: {out['q'].get('prompt', out['q']['kind'])}")
    if out['result']:
        print(f"結果: {out['result']}")
    ev = out['ev'] if a.log else out['ev'][-40:]
    print(f"\n―― 出来事（{'全部' if a.log else '最新40件'}）――")
    for e in ev:
        print(ev_line(e))


if __name__ == '__main__':
    main()
