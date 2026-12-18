"""Build the two school pathways. Run from the course root."""
from pathlib import Path
import argparse
import json
import re
import yaml

BASE = Path(__file__).parent
ART = Path('../illustrations')
CREDIT = 'S. Le Boulanger'
AUTHOR = dict(author=CREDIT, date='2026-12-18T12:00:00+01:00')
STEPS = ['activate', 'input', 'practise', 'apply', 'reflect']
SKILLS = ['lesen', 'schreiben']
CODES = {
    'A1': ['REC.overall-reading-comprehension.01', 'INT.notes-messages-and-forms.01'],
    'A2': ['REC.reading-for-information-and-argument.01', 'INT.notes-messages-and-forms.02'],
    'B1': ['REC.reading-for-information-and-argument.03', 'MED.processing-text.11'],
    'B2': ['REC.overall-reading-comprehension.01', 'PROD.overall-written-production.01'],
    'C1': ['REC.overall-reading-comprehension.02', 'PROD.overall-written-production.02'],
}
# One subject for each situation, in lesson order.
SUBJECTS = dict(a='alltag', b='arbeit', g='gesellschaft', k='kultur',
                w='wissenschaft', u='umwelt', m='kommunikation')
TOPICS = {
    'gm': ['abbaa aaaaa bk', 'auaaa akka uaa', 'akuaa uaa makm', 'bgkam mu bumkb',
           'bbbbb bbbmb bb', 'ggugg u mg bgbb'],
    'e': ['aaaa k akak u wb', 'aaa aakk ku maa', 'm mmmkk mmkk km', 'mmwww mmmk kmb',
          'm bmgam gmmmmm', 'kkkkkkkkkkkk', 'ggggg mgmumgg',
          'kgkkkkkkkkkk', 'wwwwg gwwwbbb']
}
LEVELS = list(CODES)
STYLE = ['zwei bis drei Sätze', 'vier bis fünf Sätze', '60 bis 80 Wörter', '100 bis 130 Wörter', '150 bis 180 Wörter']
START = [
    'Klopfe für jede Silbe einmal auf den Tisch. Welches Wort ist am längsten? Sprich es zuerst langsam und dann noch einmal in deinem eigenen Tempo.',
    'Schreibe ein Wort auf eine Karte. Zeige es kurz und drehe die Karte um. Buchstabiere das Wort aus dem Kopf. Wo musst du noch einmal nachsehen?',
    'Zeichne eine kleine Skizze zum Titel. Schreibe zwei passende Wörter daneben. Erzähle kurz, was links und rechts zu sehen ist.',
    'Stell dir einen Ton zu diesem Titel vor. Was hörst du zuerst? Mache das Geräusch nach oder beschreibe es. Finde ein passendes Verb.',
    'Sortiere die Wörter im Titel. Welches Wort kannst du durch ein Bild zeigen? Welches kannst du mit einer Bewegung erklären? Probiere eine Möglichkeit aus.',
    'Schließe kurz die Augen. Welche Farbe passt zum Titel? Nenne die Farbe und ein Ding in dieser Farbe. Vergleiche zwei verschiedene Ideen.',
    'Schreibe den Titel oben auf ein Blatt. Sammle darunter drei Wörter, die du schon kennst. Zeige mit Pfeilen, welche Wörter zusammenpassen.',
    'Lege aus drei Dingen auf dem Tisch einen Ort. Wer könnte hier sprechen? Gib der Person einen Namen und sprich einen ersten Satz.',
    'Spiele ein kleines Ratespiel. Eine Person kennt den Titel und gibt zwei Tipps. Die andere Person darf dreimal fragen. Allein schreibst du deine Tipps auf.',
    'Erfinde einen anderen Titel mit einem Wort mehr. Was ändert sich dadurch? Lies beide Titel vor. Welchen Titel kannst du dir besser merken?',
    'Sammle mit einer Partnerin oder allein zwei passende Tätigkeiten. Wie sieht eine davon aus? Stelle sie mit den Händen dar oder zeichne sie.',
    'Nimm eine leere Karte. Schreibe den Titel in die Mitte. Notiere oben eine Frage zum Thema und unten ein Wort aus einer früheren Einheit.',
]
METHOD = [
    'Lies den Text einmal leise. Lege dann einen Finger auf die Stelle, an der du zum ersten Mal etwas über eine Person erfährst. Wenn keine Person genannt wird, suche einen Gegenstand. Schreibe einen passenden Namen oder ein Nomen auf eine Karte. Was weißt du jetzt darüber?',
    'Lies bis zum ersten Punkt. Verdecke die nächste Zeile und notiere, wie der Text weitergehen könnte. Öffne den Text. Unterstreiche den Teil, der anders ist als in deiner Idee. Erkläre den Unterschied mit einem Wort oder einer Zeichnung.',
    'Lies den Text zweimal. Suche zuerst etwas, das du sehen kannst. Suche dann etwas, das du nur weißt, weil es im Text steht. Male für die erste Stelle ein Auge und für die zweite eine Sprechblase an den Rand. Erkläre deine Wahl.',
    'Lies die Sätze mit einer kurzen Pause nach jedem Punkt. Gib jedem Satz eine Nummer. Schreibe zu jeder Nummer ein Stichwort auf. Decke den Text ab und bringe die Stichwörter noch einmal in die richtige Reihenfolge.',
    'Teile ein Blatt in zwei Hälften. Schreibe links ein Wort aus dem ersten Satz auf und rechts ein Wort aus dem letzten. Ziehe zwischen den Wörtern eine Linie. Sage, was die Wörter im Text miteinander zu tun haben.',
    'Markiere beim Lesen die Verben. Lies die Sätze zuerst ohne diese Wörter. Welche Information fehlt? Setze die Wörter wieder ein. Klopfe einmal bei jeder Handlung. Wähle eine Handlung für eine kleine Zeichnung aus.',
]
ROLES = [
    ('Nachricht', 'Beginne mit einer kurzen Anrede. Geht es um eine Person, einen Ort oder eine Sache? Nenne das gleich im ersten Satz. Stelle zum Schluss eine Frage, auf die die andere Person direkt antworten kann.'),
    ('Merkzettel', 'Wähle eine Überschrift mit höchstens vier Wörtern. Schreibe darunter die wichtigste Information zuerst. Was könnte jemand leicht vergessen? Gib diesem Punkt eine eigene Zeile. Verwende im letzten Satz ein Verb, das eine Handlung zeigt.'),
    ('Gespräch', 'Erfinde ein Gespräch zwischen zwei Personen. Schreibe die Namen vor die Beiträge. Die zweite Person fragt nach einer Einzelheit. Die erste Person antwortet mit einem ganzen Satz. Lies beide Rollen mit verschiedenen Stimmen.'),
    ('Sprachnachricht', 'Schreibe deinen Text zuerst zum Vorlesen. Begrüße die Person kurz und nenne das Thema. Sprich Namen und Zahlen langsam. Wiederhole am Ende das wichtigste Wort und höre dir die Nachricht beim Vorlesen genau an.'),
    ('Bildtext', 'Stelle dir zu deinem Text ein Foto vor. Gib dem Foto einen kurzen Namen. Beschreibe zuerst, was auf dem Bild zu sehen wäre. Schreibe dann eine Information, die das Bild allein nicht zeigen kann.'),
    ('Notiz im Tagebuch', 'Schreibe aus der Sicht einer Person, die dabei ist. Beginne mit „Heute“. Nenne eine Einzelheit aus dem Text und ergänze ein persönliches Gefühl. Was wünschst du dir für morgen?'),
]
ADVANCED = [
    ('Kurzkommentar', 'Formuliere deine Position im ersten Satz. Mache kenntlich, welche Aussage der Vorlage du aufgreifst. Schließe mit einem Einwand, der deine Position einschränkt.'),
    ('Redaktionsnotiz', 'Benenne zuerst die Aufgabe der Redaktion. Kennzeichne den aussagekräftigsten Beleg. Sage, was dein Vorschlag leisten soll, und benenne eine Frage, die die Redaktion noch klären muss.'),
    ('Fachgespräch', 'Lass zwei Personen zu Wort kommen. Die erste erklärt ihre Lesart, die zweite fragt nach einem konkreten Beleg. Die Reaktion soll zeigen, inwieweit die erste Lesart Bestand hat.'),
    ('Einführender Vortrag', 'Formuliere einen Einstieg, der das Publikum an eine Einzelheit heranführt. Leite daraus die zentrale Frage ab. Beende den Vortrag mit einem Ergebnis und einer präzisen Einschränkung.'),
    ('Text für eine Ausstellung', 'Gib dem Beitrag einen kurzen Titel. Führe das Publikum von einer konkreten Beobachtung zu einer übergreifenden Frage. Beziehe die Art der Darstellung in deinen letzten Satz ein.'),
    ('Schriftliche Stellungnahme', 'Skizziere die Ausgangsfrage. Beziehe Stellung und verknüpfe ein kurzes Zitat mit deiner Begründung. Prüfe, welche andere Deutung oder Entscheidung vertretbar bleibt.'),
]
DISCUSS = [
    'Lies den Titel als These. Welche Erwartung weckt er? Formuliere eine alternative Überschrift, die eine andere Deutung zulässt. Notiere, welches Wort für den Unterschied entscheidend ist.',
    'Entwirf eine Leitfrage zum Titel und eine bewusst engere Nachfrage. Lege fest, welcher Beleg dir helfen würde, zwischen zwei denkbaren Antworten zu entscheiden.',
    'Wer könnte dieses Thema aus eigener Erfahrung schildern? Notiere zwei Personen mit unterschiedlichen Interessen. Formuliere für jede Person eine Frage, deren Antwort du noch nicht kennst.',
    'Schreibe den Titel über zwei Spalten. Sammle links Begriffe, die möglichst sachlich klingen, und rechts Formulierungen, die bereits eine bestimmte Wertung nahelegen. Vergleiche ein Paar.',
    'Überlege, wie das Thema im Radio, in einem Bild und in einem kurzen Zeitungstext angekündigt werden könnte. Formuliere zwei Anfänge und vergleiche die Wirkung des Mediums.',
    'Formuliere eine erste Erwartung an das Thema. Notiere daneben eine Beobachtung, die dich zur Revision dieser Erwartung bewegen könnte. Halte die Begründung für den späteren Vergleich fest.',
]
CLOSE = [
    'Markiere den Satz, auf den du dich bei der Auslegung am ehesten berufen würdest. Entferne ihn probeweise aus der Vorlage. Welche Annahme würdest du jetzt anders bewerten? Halte vor jeder weiteren Bearbeitung Wortlaut und Folgerung getrennt fest.',
    'Lies zuerst nur die Verben und ordne sie den handelnden Personen oder Dingen zu. Wer handelt selbst, wer wird bloß erwähnt? Formuliere einen Satz aus einer anderen Perspektive. Achte darauf, ob der Text deine Formulierung tatsächlich stützt.',
    'Zerlege die Vorlage in zwei Sinnabschnitte. Wähle für jeden Abschnitt eine Zwischenüberschrift ohne Wertung. Beschreibe den gedanklichen Übergang zwischen beiden Abschnitten. Welche Verbindung musst du selbst herstellen, weil sie unausgesprochen bleibt?',
    'Markiere eine Angabe, deren Bedeutung sich aus dem Kontext ergibt. Erkläre sie zunächst ohne Verweis auf den übrigen Text. Ergänze dann genau eine Information aus der Vorlage. Wodurch wird deine Erklärung präziser?',
    'Unterscheide zwischen konkret benannten Einzelheiten und einer möglichen Deutung des Sachverhalts. Stelle jeder Deutung eine Frage gegenüber, die man anhand des Materials beantworten müsste. Benenne eine Frage, für die das Material nicht ausreicht.',
    'Wähle die beiden Sätze aus, die sich gegenseitig am stärksten erklären oder in Spannung zueinander stehen. Stelle sie einander direkt gegenüber. Formuliere eine Verbindung, ohne eine unbelegte Ursache zu ergänzen.',
]
EXTEND = [
    'Schreibe zwei Wörter aus deiner Antwort auf einzelne Karten. Ändere eines davon. Was passt jetzt im zweiten Satz noch? Lies beide Fassungen laut und zeige auf das neue Wort.',
    'Verbinde zwei Aussagen sinnvoll mit „und“, „aber“ oder „weil“. Prüfe, ob beide Informationen erhalten bleiben. Lies den neuen Satz in einem ruhigen Tempo vor und markiere eine sinnvolle Pause.',
    'Versetze dich in eine weitere beteiligte Person. Welche Information ist für sie wichtig? Füge einen Satz in der Ich-Form hinzu. Kennzeichne den Perspektivwechsel durch eine neue Zeile und benenne die Person.',
    'Trenne Aussage und Folgerung. Markiere sprachlich, wie sicher deine Folgerung ist. Formuliere eine plausible Alternative und entscheide, welche Lesart du für dein Publikum zuerst aufgreifen würdest.',
    'Prüfe, welche Prämisse dein erster Entwurf stillschweigend voraussetzt. Lege sie in einem Einschub offen. Erprobe dann eine Fassung, die den Einschub durch einen eigenständigen Einwand ersetzt. Begründe die Wahl der endgültigen Satzform.',
]

def encode(meta, body):
    return '---\n' + yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=500) + '---\n\n' + body.strip() + '\n'


def save(stem, meta, body):
    path = Path('content', stem)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(encode(meta, body))


def pathinfo(path):
    return {k: f'/daf/{path}.{suffix}' for k, suffix in [('file','pdf'), ('thumbnail','png')]}


def load():
    cards = {}
    questions={}
    for line in (BASE/'lesefragen.txt').read_text().splitlines():
        if line.startswith('# '):
            _,branch,year = line.split()
            questions[branch,int(year)]=[]
        elif line:
            questions[branch,int(year)].append(line.split('|'))
    assert len(questions)==15 and all(len(q)==12 for q in questions.values())

    for line in (BASE/'werkstatt.txt').read_text().splitlines():
        if line.startswith('# '):
            level = line[2:]
            cards[level] = []
        elif line:
            cards[level].append(line.split('|'))
    for line in (BASE/'unterricht.txt').read_text().splitlines():
        if not line:
            continue
        if line.startswith('# '):
            _, track, grade, level, theme = line.split(' ',4)
            grade, n = int(grade), 0
            continue
        n += 1
        heading, scene, fact, extra, task = line.split('|')
        art, title = heading.split(' ',1)
        terms = re.findall(r'_(\w+)',scene)
        assert len(set(terms)) == 4 and len(terms) == 4, line
        true, false = re.search(r'\[([^/]+)/([^\]]+)\]',fact).groups()
        evidence = re.sub(r'\[.*?\]',true,fact)
        error = re.sub(r'\[.*?\]',false,fact)
        detail = re.search(r'\[(.*?)\]',extra)[1]
        new = re.sub(r'\[|\]','',extra)
        slot = (n-1+(grade-5)*3+(5 if track=='e' else 0)) % 12
        yield (track, grade, level, theme, n, art, title, scene.replace('_',''), terms,
               evidence, error, true, false, new, detail, task, cards[level][slot], slot, questions[track,grade][n-1])


def render(values, plates, print_media=False):
    (track, grade, level, theme, n, art, title, scene, terms, evidence, error,
     true, false, new, detail, task, card, slot, (question,model)) = values
    form, rule, challenge, solved = card
    j = LEVELS.index(level)
    label = 'G+M' if track == 'gm' else 'E'
    kind, plan = (ADVANCED if grade>=9 else ROLES)[(slot+grade)%6]
    warm = DISCUSS[slot%6] if grade>=9 else START[slot]
    method = (CLOSE if grade>=9 else METHOD)[(slot+grade)%6]
    length = STYLE[j]
    focus = EXTEND[j]
    words = ', '.join(terms)
    caption = plates[art]['title']['de']
    section = f'track_{track}_kl{grade:02d}'
    slug = re.sub(r'[^a-z0-9]+','-',title.lower().replace('ä','ae').replace('ö','oe').replace('ü','ue').replace('ß','ss')).strip('-')
    stem = f'unit{n:02d}_{slug}'
    page = f'{section}/units/{stem}'
    name = f'{section}_{stem}'
    key = f'{page}_exam'
    full = f'{scene} {evidence}'
    headline = f'Einheit {n} — {title}'
    minutes = [20,25,30,40,55][j]
    goals = [f'Ich kann im Text „{title}“ eine falsche Angabe verbessern.',
             f'Ich kann die Regel „{form}“ an einem Beispiel zeigen.',
             f'Ich kann einen eigenen Beitrag zum Thema „{title}“ verfassen.']
    topic = SUBJECTS[TOPICS[track][grade-5].replace(" ","")[n-1]]
    base = dict(cefr_level=level, track=track, klassenstufe=grade, cartoon=art, unit_nr=n, unit_slug=slug,
                cefr_can_do=goals, skills_focus=[*SKILLS,'sprechen'], pruefungs_module=SKILLS.copy(),
                topic=topic, tags=[f'level-{level.lower()}',f'klasse-{grade}',f'topic-{topic}'],
                materials_status='ready', **AUTHOR)
    curriculum = dict(framework='boulingua-curriculum', level=level, implements=[level+'.'+c for c in CODES[level]],implements_basis='proposed')
    worksheet = f'materials/worksheets/{name}'
    exam = f'downloads/{level.lower()}/{stem}_exam'
    materials = dict(worksheet=pathinfo(worksheet),worksheet_teacher=pathinfo(worksheet+'-teacher'),
                     presentation=pathinfo(f'materials/presentations/{name}'))
    paper = dict(assessment=pathinfo(exam),assessment_teacher=pathinfo(exam+'-teacher'))
    unit = dict(page_type='unit', title=headline, **base, description=f'Deutsch · {label} · Klasse {grade} · {theme} · {form}',
                curriculum=curriculum, steps=STEPS, material_slug=name, **materials,
                exam=dict(page=key, format='module-practice', duration_minutes=minutes, points=10, skills=SKILLS.copy()))
    assessment = dict(page_type='exam', title='Prüfungsübung — '+headline, **base,
                      curriculum={**curriculum,'level_basis':'derived-from-unit'},material_slug=name+'-exam',
                      assessment_review='pending', **paper)

    intro = f"""**Deutsch · Klasse {grade} · {label} · {level}** — {theme}

## Lernziele

- """ + '\n- '.join(goals)
    activate = f"""Was fällt dir zu „{title}“ ein? {warm}

Sieh dir das Bild „{caption}“ auf dem Arbeitsblatt an. Ohne Bild kannst du mit dem Bildtitel arbeiten. Was passt schon zum Thema? Was könnte im Text anders sein? Schreibe ein Wort auf, das du im Text erwartest. Vergleiche deine Vermutung erst nach dem Lesen mit dem Text.

**Dein Ziel für heute** — {task} Wer könnte deinen Beitrag lesen oder hören? Überlege zuerst, was diese Person schon weiß. Was musst du dafür wissen? Stelle schon jetzt eine Frage. Hebe sie für den Schluss auf."""
    reading = f"""### {title}

{full}

**Wortschatz**

*{words}.*

{method}

Lies die vier Wörter einzeln. Zeige auf die Stelle, an der jedes Wort im Text steht. Schreibe zu „{terms[0]}“ ein Wort in einer anderen Sprache, eine Erklärung oder ein Zeichen. Mache das auch für „{terms[-1]}“. Welches der vier Wörter hilft dir besonders, den Text zu verstehen? Schreibe ein Beispiel mit diesem Wort. Decke in deinem Beispiel das Wort ab und bitte eine andere Person, die Lücke zu ergänzen. Allein probierst du das später selbst aus.

### Sprachwerkstatt — {form}

{rule}

Lies die Regel zu zweit oder allein. Schreibe ein kurzes Beispiel auf die Rückseite deiner Wortkarte. Markiere die Stelle, die du dir merken willst. Decke die Regel ab und sage mit eigenen Worten, was du prüfen musst."""
    prompts = [
        ('Eine Angabe prüfen',f'Jemand hat sich diese Zeile gemerkt. „{error}“ Welche Stelle stimmt nicht? Lies noch einmal den letzten Satz im Text. Schreibe die ganze Zeile richtig auf. Markiere nur die Wörter, die du ändern musstest. Lies erst die falsche und dann die richtige Fassung vor.'),
        ('Wörter finden',f'Zwischen „{terms[0]}“ und „{terms[3]}“ fehlen zwei Wörter aus der Liste. Schreibe beide in der Reihenfolge des Textes auf. Nimm das zweite der beiden Wörter und bilde damit einen neuen Satz. Du darfst dazu eine Person, eine Zeit oder einen Ort erfinden. Zeichne einen kleinen Stern neben die neue Information.'),
        (form,f'{challenge}\n\nArbeite zuerst ohne Hilfe. Vergleiche dann deine Lösung mit der Regel. Lies deine Antwort leise vor. Welche Stelle musst du beim Sprechen besonders beachten? Kreise diese Stelle ein. Schreibe eine zweite Fassung mit einem anderen passenden Wort.'),
        ('Ein Gespräch beginnen',f'Eine Person kennt nur die Überschrift „{title}“. Die andere kennt den ganzen Text. Beginne mit einer Frage zum Wort „{terms[1]}“. Antworte mit einer Information aus dem Text. Frage danach etwas, das der Text offenlässt. Gib zu, wenn du die Antwort noch nicht kennst. Wechselt die Rollen oder schreibe beide Rollen mit verschiedenen Zeichen auf.'),
        ('Den Text weitergeben',f'Schreibe einen kurzen Beitrag für die Klasse. Dein Format für diese Aufgabe ist „{kind}“. {plan} Verwende eine genaue Angabe aus dem Text. Lies deinen Beitrag einer anderen Person vor oder nimm beide Rollen selbst ein. Was versteht man schon ohne den Ausgangstext?'),
    ]
    if grade>=9:
        prompts[1]=('Wortwahl vergleichen',f'Vergleiche die Verwendung von „{terms[1]}“ und „{terms[2]}“ im Text. Welches Wort steht zuerst? Zitiere beide Stellen in ihrem unmittelbaren Zusammenhang. Ersetze eine der beiden Stellen durch eine Umschreibung und beschreibe, welche Bedeutungsnuance dadurch verloren geht oder hinzukommt.')
        prompts[3]=('Nachfragen und vermitteln',f'Eine andere Gruppe kennt nur die Überschrift „{title}“. Erläutere zunächst den Zusammenhang, in dem das Wort „{terms[1]}“ vorkommt. Stelle dann eine Rückfrage, die der Text nicht beantwortet. Spielt das Gespräch mit vertauschten Rollen oder zeichnet zwei kurze Gesprächsbeiträge schriftlich auf.')
        reading=reading[:reading.index('Lies die vier Wörter einzeln.')] + f'Wähle zwei Begriffe aus dem Wortschatz und erkläre ihre Funktion in der Vorlage. Unterscheide dabei zwischen dem allgemeinen Wortgebrauch und der Bedeutung in diesem konkreten Fall. Welche Information müsste eine Person kennen, die deine Erklärung in eine andere Sprache überträgt?\n\n' + reading[reading.index('### Sprachwerkstatt'):]
    if track == 'gm':
        support = f'**G · Mit Hilfe** — Beginne mit „Es geht um …“. Benutze dafür ein Wort aus der Liste. Lies die richtige Zeile aus Aufgabe 1 und formuliere sie noch einmal. Für deine Frage kannst du „Wer“, „Was“ oder „Wo“ wählen.\n\n**M · Selbstständig weiter** — {focus}'
    else:
        support = f'**Perspektive wechseln** — {focus} Gib deiner zweiten Fassung eine eigene Überschrift. Welche Formulierung klingt freundlicher, genauer oder vorsichtiger? Markiere sie und erkläre die Wirkung an einer Stelle.'
    apply = f"""### Dein Auftrag

{task} Schreibe als Orientierung {length}. Du kannst eine kleine Skizze daneben setzen. Verwende zwei Wörter aus der Liste. Baue eine passende Form aus der Sprachwerkstatt ein. Entscheide vor dem Schreiben, an wen sich dein Text richtet.

{support}

**Probe** — Lies zuerst nur den Anfang vor. Kann eine andere Person schon sagen, worum es geht? Lies den Rest vor. Bitte um eine kurze Rückmeldung mit diesen Satzanfängen. „Ich verstehe …“ und „Ich möchte noch wissen …“. Wenn du allein bist, lege den Text kurz weg. Lies ihn dann wie jemand, der das Thema gerade erst kennenlernt.

**Überarbeiten** — Beantworte die offene Frage in einer zweiten Fassung oder zeige, wo die Antwort fehlt. Prüfe danach, ob die Angabe aus Aufgabe 1 noch stimmt. Vergleiche die beiden Fassungen. Unterstreiche die Stelle, die deinem Publikum jetzt mehr hilft."""
    if grade >= 8:
        reading += f"""

### Eine zweite Stimme

Bei der Besprechung fragt jemand, ob man die Information „{true}“ einfach weglassen könnte. Probiere es aus. Lies den Text einmal mit dieser Angabe und einmal ohne sie. Welche Frage lässt sich in der zweiten Fassung schlechter beantworten? Formuliere die Frage so, dass sie keine Antwort vorwegnimmt. Vergleiche die Wirkung einer sehr kurzen Notiz mit der eines vollständigen Satzes."""
        prompts.append(('Begründet auswählen',f'Welche Fassung eignet sich besser für das Format „{kind}“? Begründe die Entscheidung mit dem Zweck deines Beitrags und einer konkreten Textstelle. Notiere zum Vergleich einen Fall, in dem deine Entscheidung anders ausfallen würde. Unterscheide dabei deutlich zwischen einer belegten Information und deiner Vermutung.'))
    if grade >= 11:
        reading += f"""

### Einwand aus der Redaktion

„Sobald eine Aussage mit einer konkreten Einzelheit verbunden ist, klingt sie glaubwürdig. Es reicht doch, wenn die Formulierung überzeugt.“ Prüfe diesen Vorschlag am Beispiel „{title}“. Nimm dazu den Ausdruck „{true}“ aus der Vorlage. Unterscheide drei Fragen. Was behauptet der Text tatsächlich? Wie genau ist die Behauptung sprachlich gefasst? Welche unabhängige Information wäre nötig, um sie über den Text hinaus zu stützen?

Entwirf eine Tabelle mit den Spalten „Wortlaut“, „Deutung“ und „offene Prüfung“. Trage zunächst nur Textstellen in die erste Spalte ein. Schreibe dann eine vorsichtige Deutung und eine weitergehende Lesart in die zweite Spalte. Suche für die letzte Spalte zu jeder Lesart ein mögliches Gegenbeispiel aus einer anderen Situation. Formuliere es als Gedankenexperiment. So bleibt sichtbar, wo deine eigene Ergänzung beginnt.

Überlege, wie die vier Begriffe „{words}“ die Aufmerksamkeit lenken. Wähle einen Begriff aus und ersetze ihn durch eine sachlichere, wertende oder bildhafte Wendung. Prüfe, ob sich damit neben dem Ton auch der Tatsachengehalt verschiebt. Verwirf eine Formulierung, die etwas hinzufügt, was sich nicht rechtfertigen lässt. Halte den Grund für deine Entscheidung fest."""
        prompts += [
            ('Ein Argument rekonstruieren',f'Schreibe den Einwand aus der Redaktion in eigenen Worten auf. Unterscheide Behauptung, Begründung und eine stillschweigende Voraussetzung. Welche Funktion kann die Wendung „{true}“ in dieser Argumentation erfüllen? Führe eine Textstelle als Beleg an und benenne die Grenze ihrer Aussagekraft.'),
            ('Eine Gegenposition hören',f'Entwirf einen kurzen Redebeitrag für eine Person, die deinem Entwurf widerspricht. Lasse sie zunächst dein stärkstes Argument fair wiedergeben. Erst im zweiten Satz darf sie den Einwand formulieren. Vermeide pauschale Urteile über die Person. Reagiere mit einer Rückfrage, deren Antwort deine eigene Position tatsächlich verändern könnte.'),
        ]
        apply += f"""

### Zweite Fassung für eine Redaktion

Lege deinem Beitrag eine redaktionelle Notiz bei. Zitiere darin höchstens acht aufeinanderfolgende Wörter aus dem Ausgangstext. Ordne das Zitat in den Gedankengang ein und bespreche eine sprachliche Entscheidung zum Schwerpunkt „{form}“. Führe aus, was ein abweichender Satzbau oder eine andere Wortwahl nahelegen würde. Benenne anschließend den Einwand, der dich beim Schreiben am meisten beschäftigt hat.

Prüfe die Struktur deiner Notiz in umgekehrter Richtung. Lies zuerst nur den Schlusssatz und suche dann die Textstelle, die ihn trägt. Ist der Schluss weiter gefasst als der Beleg, grenze ihn ein. Berücksichtige neben der sachlichen Reichweite auch den Ton. Würde jemand, dessen Position du wiedergibst, sich in deiner Formulierung wiedererkennen? Nenne eine Formulierung, an der man das überprüfen kann.

Stelle die beiden Fassungen in einem kurzen Gespräch vor. Deine Zuhörerinnen und Zuhörer sollen am Ende ein konkretes Beispiel dafür geben können, wie eine sprachliche Einzelentscheidung die Lesart verändert. Falls du allein arbeitest, halte eine Minute lang ohne Vorlage fest, wie du die entscheidende Änderung begründen würdest. Vergleiche deine mündliche Erklärung mit der schriftlichen Notiz. Wo warst du präziser?"""
    reflection = f"""Gehe zu deiner ersten Frage zurück. Kannst du sie jetzt beantworten? Lege für jeden Punkt, den du ankreuzt, ein Beispiel aus deiner Arbeit daneben.

- [ ] Ich kann die richtige Information im Text „{title}“ zeigen.
- [ ] Ich kann „{terms[2]}“ in einem eigenen Satz benutzen.
- [ ] Ich kann ein Beispiel für „{form}“ erklären.
- [ ] Ich habe meinen Beitrag für eine bestimmte Person verbessert.

Schreibe zum Schluss einen Merksatz. Was hat dir beim Lesen am meisten geholfen? Vergleiche dein Ergebnis mit deiner ersten Idee zum Bildtitel. Notiere eine Gemeinsamkeit oder einen Unterschied. Markiere ein Wort, das du morgen ohne Hilfe schreiben möchtest. Decke dafür die Wortliste ab. Schreibe das Wort aus dem Kopf und vergleiche Buchstabe für Buchstabe. Notiere eine Frage für die nächste Stunde."""
    answers = [
        f'„{false}“ wird durch „{true}“ ersetzt. {evidence}',
        f'In der Reihenfolge des Textes stehen „{terms[1]}“ und „{terms[2]}“. Mit „{terms[2]}“ soll ein neuer, inhaltlich nachvollziehbarer Satz entstehen.',
        solved,
        f'Eine passende Rückfrage wäre „Was steht im Text zu dem Wort {terms[1]}?“ Als Textbeleg dient die Stelle „{next(s for s in re.split(r"(?<=[.!?]) ",scene) if terms[1] in s)}“ Die zweite Frage muss über den Text hinausgehen.',
        f'Form „{kind}“. Der Beitrag greift mindestens eine belegte Information auf, etwa „{true}“. Die vorgesehene Person kann die Aussage ohne Rückgriff auf das Blatt verstehen.',
    ]
    if grade>=9:
        answers[1]=f'„{terms[1]}“ steht vor „{terms[2]}“. Die Umschreibung soll die betroffene Stelle erkennbar wiedergeben. Als Veränderung zählen beispielsweise ein anderer Grad der Genauigkeit oder eine Verschiebung der Wertung.'
    if grade >= 8:
        answers.append(f'Der Ausdruck „{true}“ präzisiert die Aussage „{evidence}“ Für die ausführlichere Fassung spricht die Möglichkeit, diese Angabe nachzuprüfen. Für eine Kurzfassung kann eine Beschränkung auf den Kern sinnvoll sein, sofern die Auslassung keinen falschen Eindruck erzeugt.')
    if grade >= 11:
        answers += ['Der Einwand setzt sprachliche Präzision mit Verlässlichkeit gleich. Eine präzise Behauptung lässt sich leichter überprüfen, kann aber auch falsch sein. Die erfundene Szene belegt nur, was darin gesagt wird.', 'Die Gegenrede muss eine konkrete Position aufgreifen und deren Voraussetzung oder Konsequenz prüfen. Eine bloße Meinungsäußerung ohne Bezug auf das Argument genügt hier nicht.']
    prompts.insert(1,('Die Szene verstehen',question))
    answers.insert(1,model)
    teacher = f'Für zwei Unterrichtsphasen einplanen. Zuerst den Lesetext ohne das Ergebnis von Aufgabe 1 zeigen. Danach die Rollen tauschen. Bei der Auswertung die Texttreue und das sprachliche Ziel „{form}“ getrennt besprechen. Der eigene Beitrag löst diesen Auftrag ein. {task} Im zweiten Durchgang eine gelungene Stelle und eine konkrete Änderung benennen.'
    practice = '\n\n'.join(f'### Aufgabe {i} — {a}\n\n{b}' for i,(a,b) in enumerate(prompts,1))
    blocks = [('Aktivieren','activate',activate),('Input','input',reading),('Üben','practise',practice),
              ('Anwenden','apply',apply),('Reflexion','reflect',reflection)]
    body = intro+'\n\n'+'\n\n'.join(f'## {a} {{#{k}}}\n\n{b}' for a,k,b in blocks)
    body += '\n\n## Prüfung {#exam}\n\n[Prüfungsübung öffnen]({{< relref "'+key+'" >}}).'
    body += '\n\n## Hinweise für Lehrkräfte {#teacher-notes}\n\n'+teacher+'\n\n'+solutions(answers)
    source = f'## Quellen\n\nEigene Unterrichtsszene und Aufgaben für Boulingua. Die Situation ist erfunden. Illustration „{caption}“, [Tafel {art}](https://github.com/boulingua/illustrations/blob/main/plates/{art}.svg), {CREDIT} · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).'
    back = f'[Zum Jahrgang {label} · Klasse {grade}](/{section}/)'
    body=body+'\n\n'+source+'\n\n'+back
    save(page+'/index.md',unit,body)
    test, keytexts = examination(title,scene,evidence,new,detail,kind,plan,task,length,focus,minutes,grade)
    save(key+'/index.md',assessment,test+'\n\n'+solutions(keytexts)+'\n\n'+source+f'\n\n[Zur Lerneinheit „{title}“](/{page}/)')
    if print_media:
        from druck import publish
        publish(locals())
    return section, label, grade, theme, level, page, title, form, task


def solutions(items):
    return '{{< details title="Lösungen" role="key" >}}\n\n'+'\n\n'.join(f'{i}. {item}' for i,item in enumerate(items,1))+'\n\n{{< /details >}}'


def examination(title,scene,evidence,new,detail,kind,plan,task,length,focus,minutes,grade):
    text = f"""**{title} · {minutes} Minuten · 10 Punkte**

Arbeite allein. Du brauchst nur die beiden Texte auf diesem Blatt. Lies zuerst die Aufgaben. Notiere die Nummer vor jeder Antwort. Du darfst im Text Wörter markieren. Schreibe so, dass eine andere Person deine Antwort auch ohne deine Markierungen verstehen kann.

## Zwei Texte

**A · Die erste Nachricht**

{scene}

**B · Eine Ergänzung**

{evidence} {new}

## Aufgabe 1 — Genau lesen

Schreibe eine Information aus A auf. Schreibe dann die erste Information aus B auf. Welche weitere Angabe steht ganz am Ende von B? Unterstreiche in deiner Antwort die Wörter, die diese Angabe genau machen. Du kannst hier mit kurzen Antworten arbeiten. Ein Wort allein reicht nur dann, wenn klar bleibt, worauf es sich bezieht.

## Aufgabe 2 — Eine Frage stellen

Eine Person aus der Klasse hat nur Text A gelesen. Sie möchte die letzte Information aus B erfahren. Schreibe die Frage dieser Person auf. Achte auf das Fragewort und die Stelle des Verbs. Beantworte die Frage mit einem eigenen ganzen Satz. Benutze die Information aus B. Schreibe dann eine weitere Frage zum Thema, die beide Texte offenlassen. Hinter diese Frage schreibst du „offen“.

## Aufgabe 3 — Ein eigener Beitrag

{task} Denke an die neue Information aus B. Verwende sie dort, wo sie für die andere Person wichtig ist. Du kannst sie zum Beispiel in einem eigenen Satz ergänzen. Achte darauf, dass keine Information aus A oder B verloren geht, die dein Publikum braucht.

**Format für die Abgabe** — {kind}. {plan}

Plane ungefähr {length} ein. Die Länge ist eine Hilfe beim Planen. Du darfst eigene Vorschläge ergänzen. Zeige durch deine Wortwahl, welche Idee von dir kommt. {focus}

## Vor der Abgabe

Lies die Antwort auf Aufgabe 2 noch einmal direkt nach deiner Frage. Passen die beiden Sätze zusammen? Zeige im Text auf die Stelle, die deine Antwort belegt. Prüfe bei Aufgabe 3, ob man den Anlass erkennt. Lies den letzten Satz leise vor. Kann die andere Person verstehen, was sie jetzt tun oder wissen soll? Prüfe Satzanfänge, Verbformen und Satzzeichen."""
    if grade>=9:
        left=text.index('Schreibe eine Information aus A auf.')
        right=text.index('## Aufgabe 3')
        text=text[:left]+'''Gib den zentralen Gedanken aus A in eigenen Worten wieder. Nenne anschließend die beiden Einzelheiten, die B hinzufügt. Achte darauf, den Wortlaut eines Belegs und deine Interpretation auseinanderzuhalten. Du darfst kurz zitieren. Kennzeichne wörtliche Übernahmen mit Anführungszeichen.

## Aufgabe 2 — Eine Frage stellen

Formuliere eine präzise Frage, die sich mit der letzten Information aus B beantworten lässt. Gib eine knappe Antwort, die ihren Bezug zu A erkennen lässt. Entwickle daraus eine weiterführende Frage, die beide Vorlagen offenlassen. Bezeichne sie als „offen“ und begründe, warum das Material für eine Antwort nicht ausreicht.

'''+text[right:]
    if grade >= 11:
        text += """

Begründe in einer kurzen Randnotiz zu Aufgabe 3, welche Aussage du nur unter Vorbehalt übernehmen würdest. Unterscheide zwischen der Genauigkeit einer Formulierung und der Tragfähigkeit ihres Belegs. Benenne eine zusätzliche Quelle, die deine Deutung stützen oder entkräften könnte. Erkläre, was du dort prüfen würdest. Die Randnotiz zählt zur Begründung deiner sprachlichen Entscheidungen."""
    text += """

**Bewertung (10 Punkte)**

| Kriterium | Punkte |
| --- | --- |
| Aufgabe 1 · Drei genaue Angaben aus A und B | 0–3 |
| Aufgabe 2 · Passende Frage, Antwort und offene Frage | 0–3 |
| Aufgabe 3 · Auftrag, Ergänzung, Textform und Verständlichkeit | 0–4 |
| Gesamt | 10 |"""
    answers = [
        f'Je ein Punkt für eine korrekte Angabe aus A, etwa „{re.split(r"(?<=[.!?]) ",scene)[0]}“, und für jede der folgenden Informationen aus B. {evidence} {new}',
        f'Je ein Punkt für eine passende Frage zur Angabe „{detail}“, eine inhaltlich vollständige Antwort wie „{new}“ und eine tatsächlich offene, thematisch passende Frage.',
        f'Je ein Punkt für die Umsetzung des Auftrags, die Verwendung der Angabe „{detail}“, die erkennbare Form „{kind}“ und eine sprachlich verständliche Ausarbeitung. Eigene Ergänzungen dürfen die Vorlage nicht verfälschen.'+(' Bei der Umsetzung des Auftrags die Begründung in der Randnotiz einbeziehen.' if grade>=11 else ''),
    ]
    if grade>=9:
        answers[0]=f'Ein Punkt für eine sinngemäße Zusammenfassung von A, je ein weiterer für die beiden belegten Details aus B. {evidence} {new}'
        answers[1]+= ' Zur offenen Frage gehört eine Begründung, welche Information noch fehlt.'
    return text,answers


def navigation(rows):
    by_course = {}
    listing = []
    for row in rows:
        by_course.setdefault(row[0],[]).append(row)
    if len(by_course)!=15 or any(len(group)!=12 for group in by_course.values()):
        raise ValueError('A complete school release requires 15 groups of 12 lessons.')
    if len({r[5] for r in rows})!=180 or len({r[6] for r in rows})!=180:
        raise ValueError('Lesson identifiers and titles must each be unique.')
    for route,label,extent in [('track_gm','G+M','5–10'),('track_e','E','5–13')]:
        start=f'Deutsch · {label} · Klassen {extent}'
        desc=('Grundlegende Aufgaben mit sprachlichen Hilfen stehen neben selbstständigen Erweiterungen. '
              'Von der ersten Vorstellung bis zum Klassenrat und zum Praktikum übst du, im Alltag genau zu lesen und zu antworten.'
              if label=='G+M' else
              'Du beginnst mit einem persönlichen Wörterbuch und arbeitest später mit Berichten, Erzählungen und öffentlichen Debatten. '
              'In der Oberstufe untersuchst du Quellen und formulierst begründete eigene Positionen.')
        table=['| Klasse | Thema | GER als Orientierung | Einheiten |','| --- | --- | --- | --- |']
        for section,group in by_course.items():
            if not section.startswith(route+'_'):
                continue
            _,_,grade,theme,level,*_=group[0]
            title=f'Klasse {grade} · {label} — {theme}'
            table.append(f'| [{grade} · {label}](/{section}/) | {theme} | {level} | 12 |')
            links = ['| Einheit | Sprachwerkstatt | Anwendung |','| --- | --- | --- |']
            for i,(_,_,_,_,_,page,lesson,form,task) in enumerate(group,1):
                links.append(f'| [{i}. {lesson}](/{page}/) | {form} | {task} |')
            body=f"""[Alle Jahrgänge {label}](/{route}/) · [Kursübersicht](/uebersicht/)

Deutsch als Fremdsprache · **{level}** als Orientierung · 12 Einheiten mit Lernblatt, Folien und einer eigenen Prüfungsübung.

{desc}

[Mit der ersten Einheit beginnen](/{group[0][5]}/)

## Lernweg

""" + '\n'.join(links)+"""

## Mit dem Material arbeiten

Die Lösungen stehen in einem aufklappbaren Abschnitt und in den Fassungen für Lehrkräfte. Lies zuerst die Unterrichtsszene und arbeite die Aufgaben durch. Prüfe deinen eigenen Text erst im Anschluss. Die Prüfungsübungen dienen der Rückmeldung. Für die benotete Verwendung müssen Lehrkräfte die Passung zur Lerngruppe prüfen."""
            save(section+'/_index.md',dict(page_type='section',title=title,**AUTHOR),body)
        tab='\n'.join(table)
        body=desc+'\n\n'+tab+'\n\nDie GER-Angaben helfen bei der Auswahl der Texte. Für die Auswahl nach Sprachstand gibt es außerdem die [fünf GER-Kurse](/uebersicht/).'
        save(route+'/_index.md',dict(page_type='section',title=start,**AUTHOR),body)
        listing.append('### ['+start+'](/'+route+'/)\n\n'+tab)
    path=Path('content/uebersicht.md')
    old=path.read_text()
    prefix=old.split('</div>',1)[0].replace('60 EINHEITEN · 5 GER-STUFEN','240 EINHEITEN · 20 KURSE')
    suffix=old[old.index('| Kurs | Nr |'):]
    suffix=suffix.replace('## Modul-Verteilung gesamt','## Modul-Verteilung in den fünf GER-Kursen').replace('Jeder Kurs hat 3 Einheiten pro Modul; insgesamt:', 'In den fünf GER-Kursen entfallen jeweils drei Einheiten auf jedes Modul.')
    path.write_text(prefix+'</div>\n\n## Schule\n\nIn den beiden Schulzweigen gibt es 180 Einheiten mit eigenen Aufgaben und Prüfungsübungen. Die Jahrgangsseiten führen direkt zur jeweiligen Einheit.\n\n'+'\n\n'.join(listing)+'\n\n## GER-Kurse von A1 bis C1\n\nDie 60 Einheiten der fünf GER-Kurse richten sich an Jugendliche und Erwachsene.\n\n'+suffix)


def manifest():
    path=Path('curriculum.yml')
    old=path.read_text()
    counts={lv:0 for lv in LEVELS}
    mappings=[]
    for p in sorted(Path('content').glob('*/units/*/index.md')):
        fm=yaml.load(p.read_text().split('---\n',2)[1],Loader=yaml.CSafeLoader)
        block=fm['curriculum']
        assert block['implements_basis']=='proposed'
        counts[block['level']]+=1
        for code in block['implements']:
            mappings.append((code,p.parent.relative_to('content').as_posix()))
    assert sum(counts.values())==480
    for level,count in counts.items():
        old=re.sub(r'(?m)^  '+level+r': \d+$','  '+level+': '+str(count),old)
    old=re.sub(r'(?m)^  proposed: \d+$','  proposed: '+str(sum(counts.values())),old)
    old=re.sub(r'(?m)^  distinct_descriptors: \d+$','  distinct_descriptors: '+str(len(set(c for c,_ in mappings))),old)
    path.write_text(old[:old.index('- implements_id:')]+''.join(
        f'- implements_id: {code}\n  page: {page}\n' for code,page in mappings)+old[old.index('gaps: []'):])



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--print',action='store_true',dest='media')
    args=parser.parse_args()
    plates={d['id']:d for d in json.loads((ART/'plates.json').read_text())}
    rows=[render(row,plates,args.media) for row in load()]
    navigation(rows)
    manifest()
    print(f'{len(rows)} Einheiten')
    if args.media:
        from druck import finalize
        finalize()


if __name__ == '__main__':
    main()
