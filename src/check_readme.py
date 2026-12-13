"""Check that every decimal number and k/n count in README.md and report.md
appears in some file under results/. Report-only: edits nothing."""
import glob, re, sys

DEC = re.compile(r'(?<![\w.])-?\d+\.\d+(?![\w.])')
KN = re.compile(r'(?<![\w/.])\d+/\d+(?![\w/])')

def derived_text():
    """Numbers that are not written in any results file but follow from them
    by simple arithmetic. They are computed here, never typed."""
    import pandas as pd
    out = []
    cv = pd.read_csv('results/cv_results.csv'); te = pd.read_csv('results/test_results.csv')
    x = cv[cv.model == 'xgb']
    out.append(f"{int((x.tp + x.fn).sum())}/{int((x.tp + x.fp + x.fn + x.tn).sum())}")  # train positives / rows
    t = te[te.model == 'xgb'].iloc[0]
    out.append(f"{int(t.tp + t.fn)}/{int(t.tp + t.fp + t.fn + t.tn)}")                    # test positives / rows
    o = pd.read_csv('results/experiment_A_naive_overlap.csv')
    out.append(f"{int(o.k.sum())}/{int(o.n.sum())}")                                      # naive overlap
    b = pd.read_csv('results/experiment_B_ablation.csv').set_index('variant').mean_pr
    out += [repr(float(b['baseline'] - v)) for v in b]                                   # drop vs baseline
    return '\n'.join(out)

def load_results():
    texts = [('derived (arithmetic on results files)', derived_text())]
    for p in glob.glob('results/*'):
        if p.endswith('.png'):
            continue
        with open(p, encoding='utf-8', errors='ignore') as f:
            texts.append((p, f.read()))
    return texts

def numbers_in(text):
    return [float(m) for m in re.findall(r'-?\d+\.\d+|-?\d+(?:e-?\d+)?', text) if re.fullmatch(r'-?\d+\.\d+|-?\d+', m)]

def build_index(texts):
    idx = {}
    for p, t in texts:
        vals = set(re.findall(r'-?\d+\.?\d*(?:[eE]-?\d+)?', t))
        for v in vals:
            try:
                idx.setdefault(float(v), set()).add(p)
            except ValueError:
                pass
    return idx

def decimals(s):
    return len(s.split('.')[1]) if '.' in s else 0

def find_dec(s, idx):
    x = float(s); d = decimals(s); hits = set()
    tol = 0.5 * 10 ** (-d) + 1e-12
    for v, files in idx.items():
        if abs(v - x) <= tol and round(v, d) == round(x, d):
            hits |= files
    return hits

def find_kn(s, texts):
    return {p for p, t in texts if re.search(r'(?<![\d.])' + re.escape(s) + r'(?![\d])', t)} or \
           {p for p, t in texts if s.replace('/', ',') in t}

def strip_ignored(line):
    line = re.sub(r'\[(DOWNLOAD DATE|ARCHIVE PAGE)[^\]]*\]', '', line)
    line = re.sub(r'`[^`]*(==|\.py|\.csv|\.json|\.md)[^`]*`', '', line)
    line = re.sub(r'\b(ddof=1|seed 42|Python 3\.\d+)\b', '', line)
    line = re.sub(r'^\s*#+\s*\d+\.\s*', '', line)  # section numbers
    line = re.sub(r'^\s*\d+\.\s', '', line)         # list numbers
    return line

def main():
    texts = load_results(); idx = build_index(texts)
    found = missing = 0
    for doc in ['README.md', 'report.md']:
        with open(doc, encoding='utf-8') as f:
            lines = f.read().splitlines()
        for i, raw in enumerate(lines, 1):
            line = strip_ignored(raw)
            for m in KN.findall(line):
                hit = find_kn(m, texts)
                if hit: found += 1
                else:
                    missing += 1; print(f'NOT FOUND  {doc}:{i}  k/n {m}  | {raw.strip()[:90]}')
            for m in DEC.findall(KN.sub('', line)):
                hit = find_dec(m, idx)
                if hit: found += 1
                else:
                    missing += 1; print(f'NOT FOUND  {doc}:{i}  {m}  | {raw.strip()[:90]}')
    print(f'\nFOUND: {found}   NOT FOUND: {missing}')
    sys.exit(1 if missing else 0)

if __name__ == '__main__':
    main()
