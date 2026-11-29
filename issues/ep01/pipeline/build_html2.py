"""Build EP14 pages for ko/en/jp: 3 video pages + 4 blogs per language. Self-contained HTML,
contenteditable, hover/near '교체' button (local file picker), click-to-enlarge lightbox, italic source captions."""
import json, os, html, re, sys
sys.path.insert(0, 'tools')
from build_html import CSS as CSS0, JS as JS0
e = html.escape
IMG = 'https://raw.githubusercontent.com/soulthread88/imgs/main/issues/ep01'
VID = 'https://raw.githubusercontent.com/soulthread88/videos/main/issues/ep01'
AST = 'https://raw.githubusercontent.com/soulthread88/assets/main/issues/ep01'
AUD = 'https://raw.githubusercontent.com/soulthread88/audio/main/issues/ep01'
M = {m['key']: m for m in json.load(open('assets/manifest.json'))}


FONT = {'ko': ("Noto Sans KR", "Noto+Sans+KR"), 'en': ("Noto Sans", "Noto+Sans"), 'de': ("Noto Sans", "Noto+Sans"), 'jp': ("Noto Sans JP", "Noto+Sans+JP")}
HL = {'ko': 'ko', 'en': 'en', 'jp': 'ja', 'de': 'de'}
T = {
 'ko': dict(src='출처', swap='🔄 교체', swaparia='이미지·영상 교체', close='닫기', user='사용자 제공 파일', made='ISSUES 제작', thumb='썸네일', bgnote='배경',
   asof='2026년 11월 29일 기준 · 확인된 보도·공식 자료 기반', script='대본', narr='나레이션: Typecast ‘인화’', card='화면 카드', posts='플랫폼별 썸네일 · 게시 문구',
   title_l='제목', srt='자막 파일', srtdl='내려받기', sources='출처', toc='목차', audio='나레이션 오디오', g4k='4K 원본 MP4는 용량(GitHub 100MB 제한) 때문에 Google Drive(G:) issues/ep01 폴더에 보관 — 이 박스는 720p 미리보기입니다. ‘교체’로 4K 파일을 넣을 수 있습니다',
   summary='한눈에 보기', faq='자주 묻는 질문', chap='챕터', short_v='3분 요약 영상', law_note='형법 일부개정 법률 제21450호(2026.3.12 공포·시행) 조문 — 법무부 공포 알림·로톡 정리본'),
 'en': dict(src='Source', swap='🔄 Replace', swaparia='Replace image or video', close='Close', user='user-provided file', made='ISSUES original', thumb='thumbnail', bgnote='background',
   asof='As of November 29, 2026 · based on verified reports and official data', script='Script', narr='Narration: Microsoft Edge neural voice “Ava” (free)', card='On-screen card', posts='Thumbnails and posts by platform',
   title_l='Title', srt='Subtitle file', srtdl='download', sources='Sources', toc='Contents', audio='Narration audio', g4k='The 4K original MP4 is stored in Google Drive (G:) issues/ep01 because of GitHub’s 100 MB limit — this box plays a 720p preview. Use “Replace” to insert the 4K file',
   summary='At a glance', faq='FAQ', chap='Chapters', short_v='Three-minute summary video', law_note='Unofficial English translation of Criminal Act Article 123-2 (Act No. 21450, promulgated and in force March 12, 2026)'),
 'jp': dict(src='出典', swap='🔄 差し替え', swaparia='画像・動画を差し替え', close='閉じる', user='ユーザー提供ファイル', made='ISSUES制作', thumb='サムネイル', bgnote='背景',
   asof='2026年11月29日時点・確認できた報道と公式資料に基づく', script='台本', narr='ナレーション:Microsoft Edge 無料音声「Nanami」', card='画面カード', posts='プラットフォーム別サムネイル・投稿文',
   title_l='タイトル', srt='字幕ファイル', srtdl='ダウンロード', sources='出典', toc='目次', audio='ナレーション音声', g4k='4K原本MP4は容量(GitHubの100MB制限)のため Google Drive(G:)issues/ep01 フォルダに保管 ― このボックスは720pプレビューです。「差し替え」で4Kファイルを入れられます',
   summary='ひと目でわかる', faq='よくある質問', chap='チャプター', short_v='3分まとめ動画', law_note='韓国刑法第123条の2(法律第21450号、2026年3月12日公布・施行)の非公式日本語訳'),
 'de': dict(src='Quelle', swap='🔄 Ersetzen', swaparia='Bild oder Video ersetzen', close='Schließen', user='eigene Datei', made='Eigenproduktion ISSUES', thumb='Vorschaubild', bgnote='Hintergrund',
   asof='Stand: 29. November 2026 · auf Grundlage geprüfter Berichte und amtlicher Daten', script='Skript', narr='Sprecherin: Microsoft-Edge-Gratisstimme „Seraphina“', card='Bildschirmtafel', posts='Vorschaubilder und Posts je Plattform',
   title_l='Titel', srt='Untertiteldatei', srtdl='herunterladen', sources='Quellen', toc='Inhalt', audio='Sprachaufnahme', g4k='Das 4K-Original liegt wegen der 100-MB-Grenze von GitHub in Google Drive (G:) issues/ep01 — dieses Feld zeigt eine 720p-Vorschau. Mit „Ersetzen“ können Sie die 4K-Datei einsetzen',
   summary='Auf einen Blick', faq='Häufige Fragen', chap='Kapitel', short_v='Drei-Minuten-Zusammenfassung', law_note='Inoffizielle deutsche Übersetzung von Artikel 123-2 des koreanischen Strafgesetzbuchs (Gesetz Nr. 21450, verkündet und in Kraft am 12. März 2026)')}

LAW = {
 'ko': """<b>형법 제123조의2(법왜곡)</b><br>형사사건의 재판에 관여하는 법관, 공소를 제기하거나 유지하는 검사 또는 범죄수사에 관한 직무를 수행하는 자가 타인에게 위법 또는 부당하게 이익을 주거나 권익을 해할 목적으로 재판 또는 수사 중인 형사사건에 관하여 다음 각 호의 어느 하나에 해당하는 행위를 한 경우에는 10년 이하의 징역과 10년 이하의 자격정지에 처한다.<br>1. 법령의 적용 요건이 충족되지 아니함을 알면서도 이를 적용하거나, 적용되어야 할 법령임을 알면서도 이를 적용하지 아니하여 의도적으로 재판 및 수사의 결과에 영향을 미친 경우. 다만, 법령 해석의 합리적 범위에서 이루어진 재량적 판단은 이에 해당하지 아니한다.<br>2. 사건에 관한 증거를 인멸, 은닉, 위조 또는 변조하거나 위조 또는 변조된 증거를 그 사정을 알면서 재판 또는 수사에 사용한 경우<br>3. 폭행, 협박, 위계, 그 밖의 방법으로 위법하게 증거를 수집하거나, 적법한 증거가 존재하지 아니함을 알면서도 범죄사실을 인정한 경우""",
 'en': """<b>Criminal Act Article 123-2 (Distortion of Law)</b><br>A judge involved in the trial of a criminal case, a prosecutor who institutes or maintains a prosecution, or a person performing duties related to criminal investigation who, with the purpose of unlawfully or unjustly benefiting another person or harming another person's rights and interests, commits any of the following acts concerning a criminal case under trial or investigation shall be punished by imprisonment for not more than ten years and suspension of qualifications for not more than ten years.<br>1. Knowingly applying a statute whose requirements are not met, or knowingly failing to apply a statute that should be applied, thereby intentionally affecting the outcome of a trial or investigation; provided, that a discretionary judgment made within the reasonable range of statutory interpretation shall not fall under this item.<br>2. Destroying, concealing, forging or altering evidence relating to a case, or using forged or altered evidence in a trial or investigation with knowledge of that fact.<br>3. Collecting evidence unlawfully by assault, intimidation, deception or other means, or finding the facts of a crime while knowing that no lawful evidence exists.""",
 'jp': """<b>刑法第123条の2(法歪曲)</b><br>刑事事件の裁判に関与する裁判官、公訴を提起し又は維持する検事、又は犯罪捜査に関する職務を行う者が、他人に違法若しくは不当に利益を与え、又は権益を害する目的で、裁判又は捜査中の刑事事件に関して次の各号のいずれかに該当する行為をしたときは、10年以下の懲役及び10年以下の資格停止に処する。<br>1. 法令の適用要件が満たされていないことを知りながらこれを適用し、又は適用されるべき法令であることを知りながらこれを適用せず、意図的に裁判及び捜査の結果に影響を及ぼした場合。ただし、法令解釈の合理的な範囲で行われた裁量的判断はこれに当たらない。<br>2. 事件に関する証拠を隠滅、隠匿、偽造若しくは変造し、又は偽造若しくは変造された証拠をその事情を知りながら裁判又は捜査に使用した場合<br>3. 暴行、脅迫、偽計その他の方法で違法に証拠を収集し、又は適法な証拠が存在しないことを知りながら犯罪事実を認定した場合""",
 'de': """<b>Strafgesetzbuch Artikel 123-2 (Rechtsbeugung)</b><br>Ein Richter, der an einem Strafverfahren mitwirkt, ein Staatsanwalt, der Anklage erhebt oder vertritt, oder eine Person, die Aufgaben der strafrechtlichen Ermittlung wahrnimmt, wird, wenn sie in der Absicht, einem anderen rechtswidrig oder unberechtigt einen Vorteil zu verschaffen oder dessen Rechte und Interessen zu verletzen, in einem laufenden Straf- oder Ermittlungsverfahren eine der folgenden Handlungen begeht, mit Freiheitsstrafe bis zu zehn Jahren und dem Verlust der Amtsfähigkeit bis zu zehn Jahren bestraft.<br>1. wissentlich ein Gesetz anwendet, dessen Voraussetzungen nicht erfüllt sind, oder wissentlich ein anzuwendendes Gesetz nicht anwendet und dadurch das Ergebnis des Verfahrens absichtlich beeinflusst; Ermessensentscheidungen im vertretbaren Rahmen der Gesetzesauslegung fallen nicht hierunter.<br>2. Beweismittel vernichtet, verbirgt, fälscht oder verändert oder gefälschte oder veränderte Beweismittel in Kenntnis dieses Umstands im Verfahren verwendet;<br>3. Beweise durch Gewalt, Drohung, Täuschung oder auf andere Weise rechtswidrig erhebt oder eine Straftat als erwiesen ansieht, obwohl ihr bekannt ist, dass keine rechtmäßigen Beweise vorliegen."""}

SUM = {
 'ko': ['형법 제123조의2 ‘법왜곡죄’ — 2026.2.26 국회 통과(재석 170·찬성 163·반대 3·기권 4), 3.12 공포·시행',
        '형사사건의 법관·검사·수사관이 목적을 갖고 알면서 법을 비틀거나 증거를 인멸·조작·위법 수집하면 10년 이하 징역 + 10년 이하 자격정지',
        '경찰청 10.12 기준 1,162건 · 1만4,825명(경찰 4,355 · 검사 1,066 · 법관 877) — 56.3%는 비신분자, 885건 불송치 등 처리',
        '‘1호’ 조희대 대법원장 고발 → 7.2 각하(형벌불소급) · 유죄 확정 사례 확인되지 않음'],
 'en': ['Criminal Act Art. 123-2, the “law distortion” crime — passed Feb. 26, 2026 (170 present, 163 yes, 3 no, 4 abstentions); in force Mar. 12',
        'Judges, prosecutors and investigators in criminal cases who knowingly twist the law, or destroy, forge or unlawfully collect evidence, for an improper purpose: up to 10 years in prison + up to 10 years’ suspension',
        'Police data as of Oct. 12: 1,162 cases · 14,825 people (police 4,355 · prosecutors 1,066 · judges 877); 56.3% not covered by the law; 885 cases closed',
        'First case, against Chief Justice Cho Heedae → dismissed Jul. 2 (no retroactive punishment) · no conviction confirmed so far'],
 'jp': ['刑法第123条の2「法歪曲罪」― 2026年2月26日可決(在席170・賛成163・反対3・棄権4)、3月12日公布・施行',
        '刑事事件の裁判官・検事・捜査官が、目的をもって知りながら法をねじ曲げたり、証拠を隠滅・偽造・違法収集したりすると、10年以下の懲役+10年以下の資格停止',
        '警察庁 10月12日時点 1,162件・1万4,825人(警察官4,355・検事1,066・裁判官877)― 56.3%は対象外、885件が不送致などで処理',
        '第1号のチョ・ヒデ大法院長への告発 → 7月2日却下(刑罰不遡及)・有罪確定例は確認されず'],
 'de': ['StGB Art. 123-2, die Straftat der Rechtsbeugung — beschlossen am 26.2.2026 (170 anwesend, 163 ja, 3 nein, 4 Enthaltungen); in Kraft seit 12.3.',
        'Richter, Staatsanwälte und Ermittler in Strafsachen, die mit unlauterer Absicht wissentlich das Recht beugen oder Beweise vernichten, fälschen oder rechtswidrig erheben: bis zu 10 Jahre Haft + bis zu 10 Jahre Amtsverlust',
        'Polizeidaten Stand 12.10.: 1.162 Verfahren · 14.825 Personen (Polizei 4.355 · Staatsanwälte 1.066 · Richter 877); 56,3 % gar nicht erfasst; 885 Verfahren abgeschlossen',
        'Fall Nr. 1 gegen Gerichtspräsident Cho Heedae → am 2.7. zurückgewiesen (Rückwirkungsverbot) · bisher keine Verurteilung bestätigt']}

STATS = {
 'ko': (['기준일', '건수 · 인원', '내용'], [['3.12~3.25', '44건 · 118명', '시행 2주, 하루 약 4명꼴'], ['4월 중순', '104건 · 276명', '경찰 149 · 법관 75 · 검사 52'], ['4.27', '239건 · 3,272명', '법관 193명'], ['6월 초', '—', '송치 0건'], ['7.24', '812건 · 1만2,892명', '경찰 3,535 · 검사 727 · 법관 529'], ['10.12', '1,162건 · 1만4,825명', '경찰 4,355 · 검사 1,066 · 법관 877 · 비신분자 8,341(56.3%)']], '경찰청 집계 — 한국경제·데일리안·파이낸셜뉴스·경향신문·세계일보·연합뉴스 보도 재구성'),
 'en': (['As of', 'Cases · People', 'Details'], [['Mar. 12–25', '44 · 118', 'First two weeks, about 4 people a day'], ['mid-April', '104 · 276', 'Police 149 · judges 75 · prosecutors 52'], ['Apr. 27', '239 · 3,272', 'Judges 193'], ['early June', '—', '0 cases referred to prosecutors'], ['Jul. 24', '812 · 12,892', 'Police 3,535 · prosecutors 727 · judges 529'], ['Oct. 12', '1,162 · 14,825', 'Police 4,355 · prosecutors 1,066 · judges 877 · not covered 8,341 (56.3%)']], 'Korean National Police Agency data as reported by Hankyung, Dailian, Financial News, Kyunghyang, Segye and Yonhap'),
 'jp': (['時点', '件数・人数', '内容'], [['3月12日〜25日', '44件・118人', '施行2週間、1日約4人'], ['4月中旬', '104件・276人', '警察官149・裁判官75・検事52'], ['4月27日', '239件・3,272人', '裁判官193人'], ['6月初め', '—', '送致0件'], ['7月24日', '812件・1万2,892人', '警察官3,535・検事727・裁判官529'], ['10月12日', '1,162件・1万4,825人', '警察官4,355・検事1,066・裁判官877・対象外8,341人(56.3%)']], '韓国警察庁の集計 ― 韓国経済・デイリアン・ファイナンシャルニュース・京郷新聞・世界日報・聯合ニュースの報道を再構成'),
 'de': (['Stand', 'Verfahren · Personen', 'Details'], [['12.–25.3.', '44 · 118', 'Erste zwei Wochen, etwa 4 Personen pro Tag'], ['Mitte April', '104 · 276', 'Polizei 149 · Richter 75 · Staatsanwälte 52'], ['27.4.', '239 · 3.272', 'Richter 193'], ['Anfang Juni', '—', '0 Abgaben an die Staatsanwaltschaft'], ['24.7.', '812 · 12.892', 'Polizei 3.535 · Staatsanwälte 727 · Richter 529'], ['12.10.', '1.162 · 14.825', 'Polizei 4.355 · Staatsanwälte 1.066 · Richter 877 · nicht erfasst 8.341 (56,3 %)']], 'Daten der koreanischen Polizeibehörde nach Berichten von Hankyung, Dailian, Financial News, Kyunghyang, Segye und Yonhap')}

INTRO = {
 'ko': {'wordpress': '형법 제123조의2, 이른바 ‘법왜곡죄’가 시행된 지 9개월이 지났습니다. 이 글은 조문 전문부터 국회 통과 과정, 찬반 논리, 현장 통계, 해외 사례, 국민이 쓸 수 있는 구제 방법까지 확인된 보도와 공식 자료로 정리한 해설입니다.',
        'substack': '안녕하세요, ISSUES입니다. 이번 호는 많은 분들이 궁금해하신 ‘법왜곡죄’를 깊이 다룹니다. 판사도 고소당하는 법, 9개월 동안 무슨 일이 있었을까요? 커피 한 잔 하시며 천천히 읽어 주세요.',
        'naver': '📌 요즘 뉴스에 자주 나오는 법왜곡죄! 어렵게 느껴지시죠? 어르신들도 한 번에 이해하시도록 쉽고 크게 정리했습니다.',
        'tistory': '법왜곡죄(형법 제123조의2)의 조문, 입법 과정, 찬반 쟁점, 시행 9개월 통계, 해외 비교를 항목별로 정리했습니다. 목차를 눌러 필요한 부분만 보셔도 됩니다.'},
 'en': {'wordpress': 'It has been nine months since South Korea’s Criminal Act Article 123-2, the so-called “law distortion” crime, took effect. This explainer covers the full text, the legislative process, both sides of the debate, the latest statistics, foreign comparisons and the remedies open to citizens, based on verified reports and official data.',
        'substack': 'Hello, this is ISSUES. This issue takes a deep look at a law many of you asked about: South Korea’s new crime of law distortion. Judges can now be accused under it. What happened in its first nine months? Grab a coffee and read at your own pace.',
        'naver': '📌 Korea’s “law distortion” crime keeps making the news. It can feel complicated, so we explain it simply, in large text, step by step.',
        'tistory': 'A structured guide to Korea’s law distortion crime (Criminal Act Art. 123-2): the text, the legislative process, the main issues, nine months of statistics and foreign comparisons. Use the contents list to jump to any section.'},
 'jp': {'wordpress': '韓国の刑法第123条の2、いわゆる「法歪曲罪」が施行されて9か月がたちました。この記事では、条文から国会での可決の経緯、賛否の論理、最新の統計、海外の事例、市民が使える救済の方法まで、確認できた報道と公式資料をもとに解説します。',
        'substack': 'こんにちは、ISSUESです。今号では、多くの方から質問をいただいた韓国の「法歪曲罪」を深掘りします。裁判官まで告訴される法律、この9か月で何が起きたのでしょうか。コーヒーでも飲みながら、ゆっくりお読みください。',
        'naver': '📌 最近ニュースでよく聞く韓国の「法歪曲罪」。難しく感じますよね。シニアの方にも一度で分かるよう、大きな文字でやさしくまとめました。',
        'tistory': '韓国の法歪曲罪(刑法第123条の2)の条文、立法の経緯、賛否の争点、施行9か月の統計、海外との比較を項目別に整理しました。目次から必要な部分だけ読むこともできます。'},
 'de': {'wordpress': 'Seit neun Monaten gilt in Südkorea Artikel 123-2 des Strafgesetzbuchs, die Straftat der Rechtsbeugung. Dieser Beitrag erklärt den Wortlaut, das Gesetzgebungsverfahren, beide Seiten der Debatte, die neuesten Zahlen, den Vergleich mit Deutschland und anderen Ländern sowie die Rechtsmittel der Bürger, gestützt auf geprüfte Berichte und amtliche Daten.',
        'substack': 'Hallo, hier ist ISSUES. Diese Ausgabe widmet sich einem Gesetz, nach dem viele von Ihnen gefragt haben: Südkoreas neuer Straftat der Rechtsbeugung. Was ist in den ersten neun Monaten passiert? Nehmen Sie sich einen Kaffee und lesen Sie in Ruhe.',
        'naver': '📌 Südkoreas Straftat der Rechtsbeugung ist ständig in den Nachrichten. Wir erklären sie einfach, in großer Schrift und Schritt für Schritt.',
        'tistory': 'Ein gegliederter Leitfaden zu Südkoreas Straftat der Rechtsbeugung (StGB Art. 123-2): Wortlaut, Gesetzgebung, Streitpunkte, neun Monate Statistik und Auslandsvergleich. Über das Inhaltsverzeichnis gelangen Sie direkt zu jedem Abschnitt.'}}
EXTRA = {
 'ko': {'substack': ('이번 호의 질문', '판사와 검사의 고의적 잘못에 책임을 묻는 일과, 판결에 불만인 사람의 무분별한 고소를 막는 일 — 두 가지를 함께 지키려면 어떤 장치가 필요할까요? 답장으로 의견을 보내 주세요.'),
        'naver': ('✅ 세 줄 요약', ['판사·검사·경찰이 일부러 법을 비틀면 최대 징역 10년', '7개월 동안 1만4,825명이 고소됐지만 절반 이상은 대상도 아닌 사람', '찬성 “사법에도 책임” vs 반대 “기준 모호·판사 위축”']),
        'tistory': '태그: 법왜곡죄, 형법123조의2, 사법개혁3법, 재판소원, 대법관증원, 조희대, 형벌불소급, 독일형법339조'},
 'en': {'substack': ('A question for this issue', 'How can a country hold judges and prosecutors accountable for deliberate wrongdoing while also stopping reckless complaints from people unhappy with a verdict? Reply and tell us what you think.'),
        'naver': ('✅ Three-line summary', ['Judges, prosecutors and police who deliberately twist the law face up to 10 years in prison', '14,825 people accused in seven months, but more than half were not even covered', 'Supporters: “accountability for courts” vs critics: “vague rules, chilled judges”']),
        'tistory': 'Tags: South Korea, law distortion, Criminal Act 123-2, judicial reform, constitutional complaint, Supreme Court expansion, non-retroactivity, German Criminal Code 339'},
 'jp': {'substack': ('今号の問い', '裁判官や検事の故意の不正に責任を問うことと、判決に不満な人による無分別な告訴を防ぐこと。この二つを両立させるには、どんな仕組みが必要でしょうか。返信でご意見をお寄せください。'),
        'naver': ('✅ 3行まとめ', ['裁判官・検事・警察官がわざと法をねじ曲げると最長懲役10年', '7か月で1万4,825人が告訴されたが、半分以上は対象外の人', '賛成「司法にも責任を」vs 反対「基準があいまい・裁判官が萎縮」']),
        'tistory': 'タグ:韓国、法歪曲罪、刑法123条の2、司法改革3法、裁判訴願、大法官増員、刑罰不遡及、ドイツ刑法339条'},
 'de': {'substack': ('Die Frage dieser Ausgabe', 'Wie kann ein Land Richter und Staatsanwälte für vorsätzliches Fehlverhalten zur Verantwortung ziehen und zugleich leichtfertige Anzeigen unzufriedener Prozessbeteiligter verhindern? Antworten Sie uns und sagen Sie uns Ihre Meinung.'),
        'naver': ('✅ In drei Zeilen', ['Richter, Staatsanwälte und Polizisten, die das Recht absichtlich beugen, drohen bis zu 10 Jahre Haft', '14.825 Beschuldigte in sieben Monaten, aber mehr als die Hälfte war gar nicht erfasst', 'Befürworter: „Verantwortung für die Justiz“ vs. Kritiker: „vage Regeln, eingeschüchterte Richter“']),
        'tistory': 'Schlagwörter: Südkorea, Rechtsbeugung, StGB Art. 123-2, Justizreform, Verfassungsbeschwerde, Oberster Gerichtshof, Rückwirkungsverbot, § 339 StGB'}}
NAMES = {'youtube': 'YouTube', 'facebook': 'Facebook', 'x': 'X (Twitter)', 'shorts': 'YouTube Shorts', 'reels': 'Instagram Reels', 'tiktok': 'TikTok', 'threads': 'Threads', 'instagram_feed': 'Instagram Feed'}
RATIO = {'youtube': 'r169', 'facebook': 'r169', 'x': 'r169', 'shorts': 'r916', 'reels': 'r916', 'tiktok': 'r916', 'threads': 'r45', 'instagram_feed': 'r45'}
BG = {'youtube': 'courthouse', 'facebook': 'lady_justice2', 'x': 'gavel', 'shorts': 'lady_justice', 'reels': 'gavel_b_1', 'tiktok': 'paper_stack', 'threads': 'law_book2', 'instagram_feed': 'hourglass'}

def css(lang):
    f = FONT[lang][0]
    return CSS0.replace("'Noto Sans KR','Apple SD Gothic Neo',sans-serif", f"'{f}','Apple SD Gothic Neo','Hiragino Sans',sans-serif").replace("'Noto Sans KR',sans-serif", f"'{f}',sans-serif") + \
        (".lang-nav{float:right;font-size:16px}.lang-nav a{margin-left:10px}" if True else '')

def js(lang):
    t = T[lang]
    return JS0.replace("'닫기'", f"'{t['close']}'").replace('aria-label="닫기"', f'aria-label="{t["close"]}"').replace("'출처: 사용자 제공 파일 ('", f"'{t['src']}: {t['user']} ('") \
        .replace("'🔄 교체'", f"'{t['swap']}'").replace("'이미지·영상 교체'", f"'{t['swaparia']}'")

def src_line(key, lang):
    m = M[key]; return f"{T[lang]['src']}: {m['source']} · {e(m['author'])} ({m['license']}) — {m['page']}"

def first_image(prefixes, skip=()):
    for p in prefixes:
        for k in M:
            if (k == p or re.fullmatch(re.escape(p) + r'(_\d+|2)?', k)) and M[k]['kind'] == 'image' and k not in skip: return k
    return 'gavel'

def img_box(key, alt, lang, ratio='r169'):
    m = M[key]
    inner = (f'<video src="{VID}/broll/{key}.mp4" muted loop playsinline preload="metadata" aria-label="{e(alt)}"></video>' if m['kind'] == 'video'
             else f'<img src="{IMG}/img/{key}.jpg" alt="{e(alt)}" loading="lazy">')
    return f'<figure class="media"><div class="media-box {ratio}">{inner}</div><p class="src"><em>{src_line(key, lang)}</em></p></figure>'

def thumb_box(name, lang, alt):
    t = T[lang]
    return (f'<figure class="media"><div class="media-box {RATIO[name]}"><img src="{IMG}/thumbs/issues-ep01-{name}-{lang}-thumb.jpg" alt="{e(alt)}" loading="lazy"></div>'
            f'<p class="src"><em>{t["src"]}: {t["made"]} {t["thumb"]} ({t["bgnote"]}: {src_line(BG[name], lang).split(": ", 1)[1]})</em></p></figure>')

def video_box(url, poster, ratio, alt, note, lang):
    return (f'<figure class="media"><div class="media-box {ratio}"><video src="{url}" poster="{poster}" controls playsinline preload="metadata" aria-label="{e(alt)}"></video></div>'
            f'<p class="src"><em>{T[lang]["src"]}: {note}</em></p></figure>')

def page(title, desc, body, lang, og):
    f = FONT[lang]
    return f"""<!DOCTYPE html>
<html lang="{HL[lang]}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{og}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family={f[1]}:wght@400;500;700;800;900&display=swap" rel="stylesheet">
<style>{css(lang)}</style></head>
<body><main contenteditable="true" spellcheck="false">
{body}
</main><script>{js(lang)}</script></body></html>"""

def law(lang): return f'<div class="law">{LAW[lang]}</div><p class="src"><em>{T[lang]["src"]}: {T[lang]["law_note"]}</em></p>'
def summary(lang): return f'<div class="box sum"><b>{T[lang]["summary"]}</b><ul>' + ''.join(f'<li>{e(x)}</li>' for x in SUM[lang]) + '</ul></div>'
def stats(lang):
    h, rows, note = STATS[lang]
    return ('<table><tr>' + ''.join(f'<th>{x}</th>' for x in h) + '</tr>' + ''.join('<tr>' + ''.join(f'<td>{e(c)}</td>' for c in r) + '</tr>' for r in rows)
            + f'</table><p class="src"><em>{T[lang]["src"]}: {note}</em></p>')
def sources(L, lang): return f'<h2>{T[lang]["sources"]}</h2><ol class="sources">' + ''.join(f'<li><a href="{u}" target="_blank" rel="noopener">{e(t)}</a></li>' for t, u in L['sources']) + '</ol>'
def langnav(path_fn, lang):
    return '<p class="lang-nav">' + ' '.join(f'<a href="{path_fn(l)}"{" aria-current=page" if l == lang else ""}>{n}</a>' for l, n in (('ko', '한국어'), ('en', 'English'), ('jp', '日本語'), ('de', 'Deutsch'))) + '</p>'

def chapters_html(vid_id, sc, lang):
    p = f'out/video2/{vid_id}.chapters.json'
    if not os.path.exists(p): return ''
    ch = json.load(open(p)); ch[0][0] = 0
    fmt = lambda s: f'{int(s//3600)}:{int(s%3600//60):02d}:{int(s%60):02d}' if s >= 3600 else f'{int(s//60):02d}:{int(s%60):02d}'
    return f'<div class="box"><b>{T[lang]["chap"]}</b><br>' + '<br>'.join(f'{fmt(a)} {e(b)}' for a, b in ch) + '</div>'

def posts(P, keys, lang):
    out = [f'<h2>{T[lang]["posts"]}</h2><div class="platform-tabs">' + ''.join(f'<a href="#p-{k}">{NAMES[k]}</a>' for k in keys) + '</div>']
    for k in keys:
        p = P[k]; parts = [f'<div class="post" id="p-{k}"><h3>{NAMES[k]}</h3>', thumb_box(k, lang, f'{NAMES[k]} {T[lang]["thumb"]}')]
        if 'title' in p: parts.append(f'<p><b>{T[lang]["title_l"]}:</b> {e(p["title"])}</p>')
        if 'body' in p: parts.append('<p>' + e(p['body']).replace('\n', '<br>') + '</p>')
        for lk in ('thread', 'posts'):
            if lk in p: parts.append('<ol class="thread">' + ''.join(f'<li>{e(x)}</li>' for x in p[lk]) + '</ol>')
        if 'tags' in p: parts.append(f'<p class="tag">{e(p["tags"])}</p>')
        parts.append('</div>'); out.append(''.join(parts))
    return ''.join(out)

def script_sec(sc, lang, narr):
    out = [f'<h2>{T[lang]["script"]} ({narr})</h2>']
    for c in sc['chapters']:
        out.append(f'<h3>{e(c["title"])}</h3><p class="meta">{T[lang]["card"]}: {e(c["card"]).replace(chr(10), " / ")}</p><p>{e(c["text"])}</p>')
    return ''.join(out)

NARR = {'ko': 'Typecast ‘인화’', 'en': 'Microsoft Edge “Ava”', 'jp': 'Microsoft Edge「Nanami」', 'de': 'Microsoft Edge „Seraphina“'}

def video_page(kind, lang):
    L = json.load(open(f'scripts/{lang}_longform.json')); P = json.load(open(f'scripts/{lang}_posts.json'))
    sc = json.load(open(f'scripts/{lang}_{ {"longform": "longform", "shorts": "shorts", "feed": "feed"}[kind]}.json'))
    t = T[lang]; vid = f"issues-ep01-{ {'longform': 'long', 'shorts': 'shorts', 'feed': 'threads'}[kind]}-{lang}"
    if kind == 'longform':
        keys, ratio, tn = ['youtube', 'facebook', 'x'], 'r169', 'youtube'
        vb = video_box(f'{VID}/{vid}-preview720.mp4', f'{IMG}/thumbs/issues-ep01-long-{lang}-thumb.jpg', ratio, 'Longform', f'{t["made"]} (3840×2160, 24fps). {t["g4k"]}', lang)
        h = f'issues ep01 [YouTube Longform · Facebook · X] [{lang}]'
    elif kind == 'shorts':
        keys, ratio, tn = ['shorts', 'reels', 'tiktok'], 'r916', 'shorts'
        vb = video_box(f'{VID}/{vid}.mp4', f'{IMG}/thumbs/issues-ep01-shorts-{lang}-thumb.jpg', ratio, 'Shorts', f'{t["made"]} (2160×3840)', lang)
        h = f'issues ep01 [Shorts · Instagram Reels · TikTok] [{lang}]'
    else:
        keys, ratio, tn = ['threads', 'instagram_feed'], 'r45', 'threads'
        vb = video_box(f'{VID}/{vid}.mp4', f'{IMG}/thumbs/issues-ep01-threads-{lang}-thumb.jpg', ratio, 'Feed', f'{t["made"]} (2160×2700)', lang)
        h = f'issues ep01 [Threads · Instagram Feed] [{lang}]'
    nav = langnav(lambda l: f'../../{l}/video/issues-ep01-{kind}-{l}.html', lang)
    audio = f'<h2>{t["audio"]}</h2><audio controls preload="none" src="{AUD}/{lang}/{vid}.mp3" style="width:100%"></audio>'
    body = (nav + f'<span class="kicker">ISSUES · EP01 · {lang.upper()}</span><h1>{e(sc["title"])}</h1><p class="meta">{h} · {t["asof"]}</p>'
            + vb + chapters_html(vid, sc, lang) + summary(lang) + (law(lang) if kind == 'longform' else '') + posts(P, keys, lang)
            + script_sec(sc, lang, NARR[lang]) + audio
            + f'<h2>{t["srt"]}</h2><p><a href="{AST}/subtitles/{vid}.srt">{vid}.srt {t["srtdl"]}</a></p>' + sources(L, lang))
    return page(f'{sc["title"]} | {h}', ' / '.join(SUM[lang][:2]), body, lang, f'{IMG}/thumbs/issues-ep01-{tn}-{lang}-thumb.jpg')

def article(variant, lang):
    L = json.load(open(f'scripts/{lang}_longform.json')); t = T[lang]; ch = L['chapters']
    nav = langnav(lambda l: f'../../{l}/blog/issues-ep01-{variant}-{l}.html', lang)
    toc = f'<div class="box toc"><b>{t["toc"]}</b><ol>' + ''.join(f'<li><a href="#s{i}">{e(c["title"])}</a></li>' for i, c in enumerate(ch) if i) + '</ol></div>'
    tn = 'facebook' if variant == 'naver' else ('instagram_feed' if variant == 'substack' else 'youtube')
    parts = [nav, f'<span class="kicker">ISSUES · EP01</span><h1>{e(L["title"])}</h1><p class="meta">ISSUES · {t["asof"]}</p>',
             thumb_box(tn, lang, L['title']), f'<p class="lead">{e(INTRO[lang][variant])}</p>', summary(lang)]
    if variant in ('wordpress', 'tistory'): parts.append(toc)
    parts.append(video_box(f'{VID}/issues-ep01-shorts-{lang}.mp4', f'{IMG}/thumbs/issues-ep01-shorts-{lang}-thumb.jpg', 'r916', t['short_v'], f'{t["made"]} Shorts (2160×3840)', lang))
    used = set()
    for i, c in enumerate(ch):
        if i == 0: continue
        parts.append(f'<h2 id="s{i}">{e(c["title"])}</h2>')
        k = first_image(c['visuals'], used); used.add(k)
        parts.append(img_box(k, c['card'].replace('\n', ' · '), lang))
        if i == 1: parts.append(law(lang))
        txt = c['text']
        if variant == 'naver':
            sents = [s for s in re.split(r'(?<=[.?!])\s+|(?<=[。！？])', txt) if s.strip()]
            parts.append('<p>' + '</p><p>'.join(e(s) for s in sents) + '</p>')
        else:
            parts.append(f'<p>{e(txt)}</p>')
        if 'stats' not in used and any(w in c['card'] for w in ('1,162', '1만 4,825', '14,825', '1万4,825')):
            parts.append(stats(lang)); used.add('stats')
        if variant == 'substack' and i == 10:
            parts.append(video_box(f'{VID}/issues-ep01-threads-{lang}.mp4', f'{IMG}/thumbs/issues-ep01-threads-{lang}-thumb.jpg', 'r45', 'Q&A', f'{t["made"]} Feed (2160×2700)', lang))
    ex = EXTRA[lang]
    if variant == 'substack': parts.append(f'<div class="box"><b>{ex["substack"][0]}</b><p>{e(ex["substack"][1])}</p></div>')
    if variant == 'naver': parts.append(f'<div class="box sum"><b>{ex["naver"][0]}</b><ol>' + ''.join(f'<li>{e(x)}</li>' for x in ex['naver'][1]) + '</ol></div>')
    if variant == 'tistory': parts.append(f'<p class="tag">{e(ex["tistory"])}</p>')
    parts.append(sources(L, lang))
    return page(f'{L["title"]} | issues ep01 [{variant.capitalize()} blog] [{lang}]', ' / '.join(SUM[lang][:2]), ''.join(parts), lang, f'{IMG}/thumbs/issues-ep01-{tn}-{lang}-thumb.jpg')

if __name__ == '__main__':
    for lang in ('ko', 'en', 'jp', 'de'):
        od = f'out/html/issues/ep01/{lang}'
        os.makedirs(f'{od}/video', exist_ok=True); os.makedirs(f'{od}/blog', exist_ok=True)
        for k in ('longform', 'shorts', 'feed'):
            open(f'{od}/video/issues-ep01-{k}-{lang}.html', 'w').write(video_page(k, lang))
        for v in ('wordpress', 'substack', 'naver', 'tistory'):
            open(f'{od}/blog/issues-ep01-{v}-{lang}.html', 'w').write(article(v, lang))
    print('ok')
