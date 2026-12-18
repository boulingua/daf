"""Print editions, presentation decks and first-page previews for school lessons."""
from hashlib import sha256
from pathlib import Path
import io
import json
import re
import cairosvg
import pymupdf
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
from reportlab.lib.pagesizes import A4

HERE = Path(__file__).parent
LOCK = Path('thumbnails.lock.json')
THUMBS = json.loads(LOCK.read_text())
BLUE = '#1058D8'
INK = '#152E42'
AUX = '#415E71'
LINE = '#AEC4DA'
SKY = '#EAF3FF'
for name, weight in [('Text', 'Regular'), ('Bold', 'Bold')]:
    pdfmetrics.registerFont(TTFont(name, f'/usr/share/fonts/truetype/lato/Lato-{weight}.ttf'))


def plain(text):
    return re.sub(r'[*#]', '', text).strip()


class Book:
    def __init__(self, source, role):
        self.src, self.role = source, role
        self.slides = role == 'presentation'
        self.width,self.height = (960,540) if self.slides else A4
        self.buffer = io.BytesIO()
        self.c = canvas.Canvas(self.buffer, pagesize=(self.width,self.height), invariant=1, pageCompression=1)
        self.edition = dict(worksheet='Arbeitsblatt',worksheet_teacher='Arbeitsblatt · Lehrkraft',
                            assessment='Prüfungsübung',assessment_teacher='Prüfungsübung · Lehrkraft',
                            presentation='Folien')[role]
        self.c.setTitle(source['headline']+' · '+self.edition)
        self.c.setSubject(source['theme'])
        self.c.setAuthor('S. Le Boulanger')
        self.c.setCreator('Boulingua')
        self.c.setKeywords('DaF, Deutsch, '+source['level']+', '+source['label']+', CC BY-SA 4.0')
        self.slug = f"Deutsch  /  {source['label']}  /  Klasse {source['grade']}  /  {source['level']}  /  {source['n']:02d}"
        self.n = 0

    def text(self,x,y,value,size=11,font='Text',color=INK,align=False):
        self.c.setFont(font,size)
        self.c.setFillColor(HexColor(color))
        if align:
            x -= pdfmetrics.stringWidth(value,font,size)
        assert 0 < x and x+pdfmetrics.stringWidth(value,font,size) <= self.width-20, (value,size)
        assert 0 < y < self.height-26, (value,y)
        self.c.drawString(x,self.height-y,value)

    def line(self,x,y,width,color=LINE):
        self.c.setStrokeColor(HexColor(color))
        self.c.setLineWidth(0.7)
        self.c.line(x,self.height-y,x+width,self.height-y)

    def rect(self,x,y,w,h,color):
        self.c.setFillColor(HexColor(color))
        self.c.roundRect(x,self.height-y-h,w,h,7,fill=1,stroke=0)

    def start(self):
        if self.n:
            self.c.showPage()
        self.n += 1
        self.c.drawImage('brand/icon.png',44,self.height-57,26,26,mask='auto')
        self.text(78,51,'boulingua',20,'Bold',BLUE)
        self.text(self.width-44,49,self.slug,13 if self.slides else 10,'Bold',AUX,True)
        self.line(44,71,self.width-88,BLUE)
        self.line(44,self.height-54,self.width-88)
        self.text(44,self.height-35,'S. Le Boulanger  ·  Boulingua  ·  CC BY-SA 4.0',10 if self.slides else 9,'Text',AUX)
        self.text(self.width-44,self.height-35,f'{self.edition}   /   {self.n}',10,'Bold',BLUE,True)
        self.y = 90

    def para(self,text,size=11,bold=False,color=INK,gap=8,x=44,width=None):
        width = width or self.width-88
        font = 'Bold' if bold else 'Text'
        for line in simpleSplit(plain(text),font,size,width):
            self.y += size*1.35
            self.text(x,self.y,line,size,font,color)
        self.y += gap

    def heading(self, text):
        self.para(text,16,True,BLUE,10)

    def ruled(self,n):
        for _ in range(n):
            self.y += 23
            self.line(44,self.y,self.width-88)
        self.y += 10

    def title(self):
        self.start()
        x,y,w = (526,116,384) if self.slides else (321,82,230)
        self.artbox = pymupdf.Rect(x,y,x+w,y+w*7/12)
        width = x-58
        self.para(self.src['theme'],16 if self.slides else 11,True,BLUE,8,width=width)
        self.para(self.src['title'],37 if self.slides else 21,True,INK,10,width=width)
        self.para(self.edition,16 if self.slides else 11,True,AUX,8,width=width)
        self.y = max(self.y, self.artbox.y1+8)
        if self.slides:
            self.para(self.src['task'],23,True,BLUE)
        else:
            self.text(44,self.y+15,'Name',10,'Text',AUX)
            self.line(76,self.y+17,238)
            self.text(333,self.y+15,'Datum',10,'Text',AUX)
            self.line(370,self.y+17,181)
            self.y += 36

    def ensure(self,space):
        if self.y+space>self.height-67:
            self.start()

    def section(self,heading,txt,lines=0):
        space = (len(simpleSplit(plain(txt),'Text',11,self.width-88))*15+
                 len(simpleSplit(heading,'Bold',16,self.width-88))*22+lines*23+34)
        self.ensure(space)
        self.heading(heading)
        self.para(txt)
        if lines:
            self.ruled(lines)
        assert self.y < self.height-49, (heading,self.y)

    def worksheet(self):
        v = self.src
        self.section('01  ·  Aktivieren',v['activate'].split('\n\n')[0]+f" Schreibe eine Vermutung zu „{v['caption']}“ auf.",2)
        self.section('02  ·  Input',v['full'],0)
        self.para(v['words'],12,True,BLUE)
        self.para('Erkläre zwei der Wörter oder zeichne sie. Zeige, wo sie im Text stehen.')
        self.ruled(2)
        self.section('Sprachwerkstatt  /  '+v['form'],v['rule'])
        self.start()
        if v['grade']>=11:
            self.section('Einwand aus der Redaktion',v['reading'].split('### Einwand aus der Redaktion')[1],3)
            self.start()
        self.heading('03  ·  Üben')
        for i,(label,task) in enumerate(v['prompts'],1):
            self.section(f'{i}    {label}',task, [2,3,3,2,4,5,4,5,5][i-1])
        self.section('04  ·  Anwenden',v['apply'].split('\n\n')[1],0)
        for part in v['support'].split('\n\n'):
            self.ensure(96)
            self.para(part)
        self.ensure(166)
        self.para('Entwurf  /  Schreibe bei Bedarf auf einem weiteren Blatt weiter.',10,True,AUX)
        self.ruled(6)
        self.section('Rückmeldung',v['apply'].split('**Überarbeiten** — ')[1].split('\n')[0],2)
        if v['grade']>=11:
            self.section('Redaktion',v['apply'].split('### Zweite Fassung für eine Redaktion')[1],5)
        self.ensure(235)
        self.heading('05  ·  Reflexion')
        for check in re.findall(r'(?m)^- \[ \] (.+)',v['reflection']):
            self.para('[   ]    '+check)
        self.para('Merksatz für die nächste Stunde',10,True,AUX)
        self.ruled(2)

    def assessment(self):
        v = self.src
        self.para(f"Zeit  /  {v['minutes']} Minuten      Punkte  /  10",12,True,BLUE)
        sections = v['test'].split('\n\n## ')
        self.para(sections[0].split('\n\n')[1])
        for i,block in enumerate(sections[1:]):
            head,body=block.split('\n\n',1)
            if i==4:
                body=body.split('**Bewertung')[0]
            self.section(head,body,[0,3,4,7,0][i])
        self.ensure(155)
        self.heading('Bewertung')
        rows=v['test'].split('| --- | --- |\n')[1].strip().splitlines()
        for row in rows:
            _,name,score,_=row.split('|')
            self.y+=23
            self.text(44,self.y,name.strip(),10,'Bold' if score.strip()=='10' else 'Text')
            self.text(self.width-44,self.y,score.strip(),11,'Bold',BLUE,True)
            self.line(44,self.y+5,self.width-88)

    def deck(self):
        v = self.src
        screens = [('Einstieg',v['activate'].split('\n\n')[0]),
                   ('Lesen',v['full']),
                   ('Wörter entdecken',v['words']+'\n\n'+v['reading'].split('\n\n')[6]),
                   (v['form'],v['rule'])]
        screens.extend(v['prompts'])
        screens += [('Anwenden',v['apply'].split('\n\n')[1]),('Rückmeldung',v['support']),
                    ('Reflexion','\n\n'.join(v['goals'])+'\n\nWoran erkennst du deinen Fortschritt?')]
        for title,body in screens:
            self.start()
            self.y+=17
            self.para(title,34,True,BLUE,28)
            size = 27
            while len(simpleSplit(plain(body),'Text',size,self.width-92))*size*1.35>293:
                size -= 1
            assert size>=18
            self.para(body,size)
            assert self.y<self.height-40

    def render(self,plate,desc):
        self.title()
        if self.slides:
            self.deck()
        elif self.role.startswith('worksheet'):
            self.worksheet()
        else:
            self.assessment()
        if self.role.endswith('_teacher'):
            self.start()
            self.heading('Lösungen  /  '+self.src['title'])
            if self.role.startswith('worksheet'):
                self.para(self.src['teacher'])
                answers=self.src['answers']
            else:
                answers=self.src['keytexts']
            for i,answer in enumerate(answers,1):
                self.ensure(125)
                self.para(str(i)+'.   '+answer)
        self.c.save()
        path=Path('static',desc['file'].removeprefix('/daf/'))
        path.parent.mkdir(parents=True,exist_ok=True)
        with pymupdf.open(stream=self.buffer.getvalue(),filetype='pdf') as pdf:
            first = pdf[0]
            first.show_pdf_page(self.artbox,plate,0)
            path.write_bytes(pdf.tobytes(garbage=4, deflate=True, no_new_id=True))
            scale=1000/self.width
            pix=first.get_pixmap(matrix=pymupdf.Matrix(scale,scale),alpha=False)
            assert pix.width==1000
            preview=path.with_suffix('.png')
            pix.save(preview)
        THUMBS[path.as_posix()] = dict(pdf_sha256=sha256(path.read_bytes()).hexdigest(),
                                      png_sha256=sha256(preview.read_bytes()).hexdigest(),
                                      standard='1000px',width=1000)


def publish(source):
    entry = source['plates'][source['art']]
    raw = (Path('../illustrations')/entry['path']).read_bytes()
    assert sha256(raw).hexdigest()==entry['sha256']
    with pymupdf.open(stream=cairosvg.svg2pdf(bytestring=raw),filetype='pdf') as plate:
        for role,desc in {**source['materials'],**source['paper']}.items():
            Book(source,role).render(plate,desc)


def finalize():
    LOCK.write_text(json.dumps(THUMBS,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
