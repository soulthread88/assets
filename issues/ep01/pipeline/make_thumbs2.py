"""Per-platform, per-language thumbnails (safe zones: text kept away from mobile UI)."""
import sys, os, json
sys.path.insert(0, 'tools'); import gfx
M = {m['key']: m for m in json.load(open('assets/manifest.json'))}
Y, C = (255, 229, 0), (120, 230, 255)
P = [  # name, bg key, W, H, layout, accent
 ('youtube', 'courthouse', 3840, 2160, 'landscape', Y), ('facebook', 'lady_justice2', 3840, 2160, 'landscape', Y),
 ('x', 'gavel', 3840, 2160, 'landscape', C), ('shorts', 'lady_justice', 2160, 3840, 'portrait', Y),
 ('reels', 'gavel_b_1', 2160, 3840, 'portrait', Y), ('tiktok', 'paper_stack', 2160, 3840, 'portrait', C),
 ('threads', 'law_book2', 2160, 2700, 'feed', Y), ('instagram_feed', 'hourglass', 2160, 2700, 'feed', Y)]
TXT = {
 'ko': {'youtube': ('판사도 고소당하는', '‘법왜곡죄’ 9개월', '1만4,825명 피고소'),
        'facebook': ('사법에 책임인가,\n고소 폭탄인가', '법왜곡죄 9개월', '찬반 쟁점 총정리'),
        'x': ('법왜곡죄 시행 9개월', '유죄 확정 0건의 의미', '팩트체크'),
        'shorts': ('판사를 고소하는 나라?', '법왜곡죄 9개월', '1만4,825명 · 확정 0'),
        'reels': ('판결이 불만이면', '판사를 고소?', '실제 사례'),
        'tiktok': ('7개월 만에', '1만4,825명\n고소', '법왜곡죄'),
        'threads': ('법왜곡죄', '8가지 질문으로\n정리', 'Q&A'),
        'instagram_feed': ('법왜곡죄 9개월', '무엇이 달라졌나', '8 Q&A')},
 'en': {'youtube': ('Judges under accusation:', "Korea's law\ndistortion crime", '14,825 accused'),
        'facebook': ('Accountability or', 'a flood of\ncomplaints?', 'Both sides explained'),
        'x': ('Korea: 9 months of', 'the law distortion\ncrime', 'Fact check'),
        'shorts': ('Lose the case,', 'accuse the judge?', '14,825 accused · 0 convicted'),
        'reels': ('Unhappy with the verdict?', 'Accuse the\njudge?', 'Real cases'),
        'tiktok': ('In 7 months', '14,825\naccused', 'Korea'),
        'threads': ("Korea's law distortion crime", '8 questions,\nanswered', 'Q&A'),
        'instagram_feed': ('9 months later:', 'what changed?', '8 Q&A')},
 'de': {'youtube': ('Richter unter Anklage:', 'Südkoreas\nRechtsbeugung', '14.825 Beschuldigte'),
        'facebook': ('Verantwortung oder', 'Flut von\nAnzeigen?', 'Beide Seiten erklärt'),
        'x': ('Südkorea: 9 Monate', 'Straftat der\nRechtsbeugung', 'Faktencheck'),
        'shorts': ('Urteil verloren,', 'Richter\nanzeigen?', '14.825 Beschuldigte · 0 verurteilt'),
        'reels': ('Unzufrieden mit dem Urteil?', 'Richter\nanzeigen?', 'Echte Fälle'),
        'tiktok': ('In 7 Monaten', '14.825\nangezeigt', 'Südkorea'),
        'threads': ('Südkoreas Rechtsbeugung', '8 Fragen,\nbeantwortet', 'Q&A'),
        'instagram_feed': ('9 Monate später:', 'was hat sich\ngeändert?', '8 Q&A')},
 'jp': {'youtube': ('裁判官も告訴される', '韓国「法歪曲罪」\n9か月', '告訴1万4,825人'),
        'facebook': ('司法の責任か、', '告訴の嵐か', '賛否を総整理'),
        'x': ('韓国・法歪曲罪 施行9か月', '有罪確定0件の意味', 'ファクトチェック'),
        'shorts': ('裁判官を告訴?', '韓国「法歪曲罪」\n9か月', '1万4,825人・確定0'),
        'reels': ('判決に不満なら', '裁判官を告訴?', '実際の事例'),
        'tiktok': ('7か月で', '1万4,825人\nが告訴', '韓国'),
        'threads': ('韓国「法歪曲罪」', '8つの質問で\n整理', 'Q&A'),
        'instagram_feed': ('法歪曲罪 9か月', '何が変わった?', '8 Q&A')}}
os.makedirs('out/thumbs', exist_ok=True)
for lang in sys.argv[1:] or ['ko', 'en', 'jp', 'de']:
    gfx.LANG = lang
    for name, bg, W, H, lay, acc in P:
        l1, l2, b = TXT[lang][name]
        gfx.thumbnail(M[bg]['file'], W, H, f'out/thumbs/issues-ep01-{name}-{lang}-thumb.jpg', 'ISSUES EP01', l1, l2, b, accent=acc, layout=lay)
        print(lang, name)
