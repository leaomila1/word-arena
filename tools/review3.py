# Builds content/words-review3.csv (Excel-friendly, emoji shown) from content/words_new3.csv for teacher review.
import csv, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
rows = list(csv.DictReader(open(root / 'content/words_new3.csv', encoding='utf-8')))
ch = lambda c: ''.join(chr(int(x, 16)) for x in c.split('-'))
LANG = dict(en='English', fr='French', ru='Russian', ko='Korean', zh='Chinese')
NOTE = {
 'koala': 'Counter-evidence: the name means "no water", but a University of Sydney study found koalas do drink (they lick wet trunks) – the note says so.',
 'safari': 'Corrected during checking: Kruger became a reserve in 1898 and a national park in 1926 (not 1894).',
 'tulip': 'Evidence: a 2026 genetic study says Central Asia is the birthplace, but no single country can claim it – the note says so.',
 'shamrock': 'Evidence: the St Patrick legend was first written in 1726; historians doubt it – the note says "not sure".',
 'crab': 'Evidence: Malaysia also claims chilli crab (2009 dispute) – the note says so.',
 'campaign': 'Evidence: researchers say the campaign made Chinese dialects fade – the note includes this view.',
 'fondue': 'The "national dish" label came from a 1930s cheese marketing campaign – good for discussing how traditions are made.',
 'boomerang': 'Surprise fact: most boomerangs do not return (National Museum of Australia).',
 'cookie': 'Counter-intuitive: fortune cookies are not Chinese; exact origin is still debated (Japanese immigrants most likely).',
 'carrot': 'Dish of Koreans in the former USSR; almost unknown in Korea itself.',
 'snack': 'About a Korean product loved abroad, not about Korean being spoken there.',
 'film': 'Bollywood is only the Hindi part; Telugu and Tamil cinema also sell many tickets.',
 'ferry': 'Most sources say 1888; the company site traces its start to 1880.',
 'watch': 'Code Breaker only: Guess the Word reads "watch" as the verb (watch TV).',
 'felt': 'Code Breaker only: Guess the Word reads "felt" as the past of "feel".',
 'capital': 'Code Breaker only: Guess the Word reads "capital" as money (investment).',
 'peak': 'Code Breaker only: Guess the Word reads "peak" as "highest point" in general.',
 'pole': 'Code Breaker only: many meanings (North Pole, fishing pole).',
 'rock': 'Code Breaker only: Guess the Word reads "rock" as rock music.',
 'kiwi': 'In Guess the Word the near words are fruits; the reveal explains the bird.',
 'astronaut': 'Flag shows Kazakhstan because she launched from Baikonur.',
 'coffee': 'Two languages in one word (Malay + Hokkien) – a nice ICC example.',
}
out = [{'id': r['id'], 'word': r['word'], 'language': LANG[r['context']], 'country / place': r['country'], 'flag': ch(r['flag']),
        'clue (Code Breaker)': r['clue_text'], 'emoji': ' '.join(ch(r[k]) for k in ('emoji1', 'emoji2', 'emoji3')),
        'culture note (EN)': r['culture_note_en'], 'culture note (TH)': r['culture_note_th'], 'CEFR (estimate)': r['cefr'],
        'games': 'Code Breaker only' if r['contexto'] == 'no' else 'Both games', 'source': r['source'],
        'Claude note': NOTE.get(r['word'], ''), 'approve? (yes/no/edit)': ''} for r in rows]
with open(root / 'content/words-review3.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
print(len(out))
