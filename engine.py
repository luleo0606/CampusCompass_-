"""Local Chinese announcement classification and deadline extraction."""
import re
from datetime import date, datetime
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
TRAIN = {
 '課業':['期末考試範圍與教室','作業繳交與課程報告','選課加退選學分','補考時間及教學通知','課程停課補課安排','學期成績查詢','專題口頭發表'],
 '行政':['學雜費繳費通知','學生證補發申請','註冊與休學程序','宿舍退宿繳費','校務系統帳號更新','畢業離校手續','住宿申請截止'],
 '活動':['社團迎新活動報名','校園講座與工作坊','創新競賽參賽報名','志工服務招募','運動會參加登記','音樂會演出活動','黑客松競賽活動'],
 '資源':['獎學金助學金申請','實習職缺招募','圖書館借閱資源','心理諮商預約服務','學習輔導與家教','交換學生補助','職涯就業諮詢']}
X=[]; Y=[]
for label, examples in TRAIN.items():
 for item in examples: X.append(item); Y.append(label)
MODEL=make_pipeline(TfidfVectorizer(analyzer='char',ngram_range=(1,3)), LogisticRegression(max_iter=500, random_state=42)).fit(X,Y)
DATE=re.compile(r'(?<!\d)(\d{4})[年/.-](\d{1,2})[月/.-](\d{1,2})日?|(?<!\d)(\d{2,3})年(\d{1,2})月(\d{1,2})日?')

def extract_details(text):
    """Extract original clauses; never invent a requirement or a deadline."""
    clauses=[c.strip() for c in re.split(r'[。；;！\n]+',text) if c.strip()]
    patterns={'資格與人數':r'資格|對象|在學|每組|限額|名額|最多', '費用與獎勵':r'獎金|獎助|費用|免費|元', '報名與繳交':r'報名|申請|繳交|上傳|填寫', '時間與地點':r'日期|截止|期限|地點|教室|時間'}
    highlights=[]
    for label,pattern in patterns.items():
        matches=[c for c in clauses if re.search(pattern,c)]
        if matches: highlights.append({'label':label,'text':'；'.join(matches[:2])})
    tasks=[]
    for c in clauses:
        if re.search(r'請|須|必須|應|需|務必|備妥|準備|完成',c) and re.search(r'報名|申請|繳交|上傳|填寫|準備|備妥|組隊|提交|完成|攜帶|繳費',c):
            if c not in tasks: tasks.append(c)
    return highlights,tasks[:10]

def analyze(text, today=None):
    """Never infer unspecified years or label a generic date as a deadline."""
    today=today or date.today(); text=text.strip()
    if not text or len(text)>20000: raise ValueError('請輸入 1 至 20000 字')
    probs=MODEL.predict_proba([text])[0]; idx=int(probs.argmax()); score=float(probs[idx]); label=MODEL.classes_[idx] if score>=0.35 else '待確認'
    dates=[]
    for m in DATE.finditer(text):
        y,mo,d=map(int,m.groups()[:3] if m.group(1) else m.groups()[3:]); y=y if m.group(1) else y+1911
        try: day=date(y,mo,d)
        except ValueError: continue
        # Only local clause context, avoiding adjacent sentences.
        left=re.split(r'[。；;\n，,]',text[max(0,m.start()-24):m.start()])[-1]
        right=re.split(r'[。；;\n，,]',text[m.end():m.end()+18])[0]
        deadline=bool(re.search(r'截止|最晚|期限|繳交至|報名至',left+right) or re.match(r'\s*(?:\d{1,2}:\d{2}\s*)?前',right))
        dates.append({'date':day.isoformat(),'kind':'截止候選' if deadline else '一般日期','evidence':left+m.group()+right,'days':(day-today).days})
    deadlines=[d for d in dates if d['kind']=='截止候選']
    priority='待確認' if not deadlines else ('已過期' if all(d['days']<0 for d in deadlines) else ('近期' if any(0<=d['days']<=3 for d in deadlines) else '稍後'))
    highlights,tasks=extract_details(text)
    return {'highlights':highlights,'tasks':tasks,'category':str(label),'score':round(score,3),'priority':priority,'dates':dates,'summary':text[:100]+('…' if len(text)>100 else ''),'text':text}

def calendar_event(title, day):
    dt=date.fromisoformat(day); safe=title.replace('\\','\\\\').replace('\r','').replace('\n','\\n').replace(',','\\,').replace(';','\\;')
    import uuid
    from datetime import timedelta, timezone
    return '\r\n'.join(['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//CampusCompass//TW','BEGIN:VEVENT','UID:'+str(uuid.uuid4())+'@campuscompass','DTSTAMP:'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'),'DTSTART;VALUE=DATE:'+dt.strftime('%Y%m%d'),'DTEND;VALUE=DATE:'+(dt+timedelta(days=1)).strftime('%Y%m%d'),'SUMMARY:'+safe,'END:VEVENT','END:VCALENDAR',''])
