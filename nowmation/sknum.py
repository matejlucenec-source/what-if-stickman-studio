"""Slovak numbers for TTS (owner 2026-12-17: "1,5 milióna balónov" was read as nonsense).
Digits become separate Slovak words ("1986" -> "tisíc deväťsto osemdesiat šesť"): Google's Slovak voices misread long glued
number words, so every part is its own word. Only the text sent to TTS changes; captions keep the digits."""
import re

U = ['nula', 'jeden', 'dva', 'tri', 'štyri', 'päť', 'šesť', 'sedem', 'osem', 'deväť', 'desať', 'jedenásť', 'dvanásť', 'trinásť',
     'štrnásť', 'pätnásť', 'šestnásť', 'sedemnásť', 'osemnásť', 'devätnásť']
T = {2: 'dvadsať', 3: 'tridsať', 4: 'štyridsať', 5: 'päťdesiat', 6: 'šesťdesiat', 7: 'sedemdesiat', 8: 'osemdesiat', 9: 'deväťdesiat'}
H = {1: 'sto', 2: 'dvesto', 3: 'tristo', 4: 'štyristo', 5: 'päťsto', 6: 'šesťsto', 7: 'sedemsto', 8: 'osemsto', 9: 'deväťsto'}


def _lt1000(n):
    w = []
    if n >= 100: w.append(H[n // 100]); n %= 100
    if n >= 20: w.append(T[n // 10]); n %= 10; n and w.append(U[n])
    elif n: w.append(U[n])
    return w


def words(n):
    if n == 0: return 'nula'
    w = []
    for val, one, few, many in ((10 ** 9, 'miliarda', 'miliardy', 'miliárd'), (10 ** 6, 'milión', 'milióny', 'miliónov'), (1000, 'tisíc', 'tisíc', 'tisíc')):
        if n >= val:
            k = n // val; n %= val
            if k == 1: w.append(one if val != 1000 else 'tisíc')
            else:
                kw = _lt1000(k)
                if val == 10 ** 9 and k in (2,): kw = ['dve']
                if val == 1000 and k == 2: kw = ['dve']
                w += kw + [few if 2 <= k <= 4 else many]
    w += _lt1000(n)
    return ' '.join(w)


def say(text):
    def dec(m):
        a, b = m.group(1).replace(' ', '').replace('\u00a0', ''), m.group(2)
        if b == '5': return f'{words(int(a))} a pol'
        return f'{words(int(a))} celá {" ".join(U[int(c)] for c in b)}'
    text = re.sub(r'(\d+)\s*%', lambda m: m.group(1) + ' percent', text)
    text = re.sub(r'(\d{1,3}(?:[ \u00a0]\d{3})+|\d+)[,.](\d+)(?!\d)', dec, text)
    text = re.sub(r'\d{1,3}(?:[ \u00a0]\d{3})+|\d+', lambda m: words(int(re.sub(r'\D', '', m.group(0)))), text)
    return text.replace('jeden a pol milióna', 'jeden a pol milióna').replace('jeden a pol miliónov', 'jeden a pol milióna')


if __name__ == '__main__':
    for s in ('V roku 1986 vypustili 1,5 milióna balónov.', 'Má 26 metrov a 2 500 000 ľudí, 90 % a 0,3 sekundy.', '21 dní, 1 000 km'):
        print(say(s))
