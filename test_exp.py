import re

tests = [
    ('5 years of experience in Python', 5),
    ('8+ years of professional experience', 8),
    ('Experience: 6 years', 6),
    ('3 yrs exp in backend', 3),
    ('over 10 years in data science', 10),
    ('12+ years', 12),
    ('2018 - 2024 Google\n2015 - 2018 Amazon', 9),
    ('2019 to present at Microsoft\n2015-2019 at IBM', 10),
    ('Jan 2020 - Dec 2023 Software Engineer', 3),
    ('Senior Dev\n2017 \u2013 2021\nJunior Dev\n2014 \u2013 2017', 7),
]

def extract_exp(text):
    exp = 0
    ep1 = re.search(r'(\d+)\+?\s*years?\s+of\s+(?:professional\s+|relevant\s+|work\s+)?experience', text, re.I)
    ep2 = re.search(r'experience\s*[:\s]\s*(\d+)\+?\s*years?', text, re.I)
    ep3 = re.search(r'(\d+)\+?\s*yrs?\.?\s+(?:of\s+)?(?:exp|experience)', text, re.I)
    ep4 = re.search(r'over\s+(\d+)\s+years?', text, re.I)
    ep5 = re.search(r'(\d+)\+\s*years?', text, re.I)
    if ep1:   exp = int(ep1.group(1))
    elif ep2: exp = int(ep2.group(1))
    elif ep3: exp = int(ep3.group(1))
    elif ep4: exp = int(ep4.group(1))
    elif ep5: exp = int(ep5.group(1))
    if not exp:
        norm = re.sub(r'[\u2013\u2014\u2012\u2015]', '-', text)
        # Match YYYY-YYYY, YYYY to present, and month YYYY - month YYYY
        simple = re.findall(
            r'(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+)?((?:19|20)\d{2})\s*(?:-|to)\s*(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+)?((?:19|20)\d{2}|present|current|now)',
            norm, re.IGNORECASE
        )
        now = 2025
        segs = []
        for s, e in simple:
            sy = int(s)
            ey = now if re.match(r'present|current|now', e, re.IGNORECASE) else int(e)
            if ey >= sy >= 1970:
                segs.append([sy, ey])
        if segs:
            segs.sort()
            merged = [segs[0]]
            for seg in segs[1:]:
                if seg[0] <= merged[-1][1]:
                    merged[-1][1] = max(merged[-1][1], seg[1])
                else:
                    merged.append(seg)
            exp = min(sum(e - s for s, e in merged), 45)
    return exp

all_pass = True
for text, expected in tests:
    got = extract_exp(text)
    ok = got == expected
    if not ok:
        all_pass = False
    print(f"{'PASS' if ok else 'FAIL'}  expected={expected}  got={got}  {text[:45]!r}")

print()
print('All passed!' if all_pass else 'Some tests failed.')
