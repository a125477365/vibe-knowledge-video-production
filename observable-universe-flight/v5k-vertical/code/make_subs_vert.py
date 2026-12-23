import re, math
def parse(t):
    h,m,s=t.split(':'); return int(h)*3600+int(m)*60+float(s)
def fmt(t):
    return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
def split_text(text,maxlen=20):
    if len(text)<=maxlen: return [text]
    # split at punctuation nearest middle, recursively
    best=None
    for i,ch in enumerate(text):
        if ch in '，。；、' and 6<=i+1<=len(text)-6:
            score=abs((i+1)-len(text)/2)
            if best is None or score<best[0]: best=(score,i+1)
    if best is None:
        mid=len(text)//2
        while mid>6 and text[mid-1].isascii() and (text[mid-1].isalnum() or text[mid-1]=='-') and mid<len(text) and text[mid].isascii() and (text[mid].isalnum() or text[mid]=='-'):
            mid-=1
        return split_text(text[:mid],maxlen)+split_text(text[mid:],maxlen)
    i=best[1]; return split_text(text[:i],maxlen)+split_text(text[i:],maxlen)
def convert(inp,outp,title):
    cues=[]
    for line in open(inp,encoding='utf-8'):
        if line.startswith('Dialogue:'):
            p=line.strip().split(',',9); cues.append((parse(p[1]),parse(p[2]),p[9]))
    out=[f"""[Script Info]
Title: {title}
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
ScaledBorderAndShadow: yes
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Microsoft YaHei,32,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,3,2,2,36,36,64,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"""]
    n=0
    for a,b,text in cues:
        parts=split_text(text,20)
        total=sum(len(x) for x in parts); t=a
        for j,part in enumerate(parts):
            dur=(b-a)*len(part)/total
            end=b if j==len(parts)-1 else t+dur
            out.append(f"Dialogue: 0,{fmt(t)},{fmt(end)},Default,,0,0,0,,{part}")
            t=end; n+=1
    open(outp,'w',encoding='utf-8').write('\n'.join(out)+'\n')
    print(outp,'cues',len(cues),'->',n,'maxlen',max(len(x.split(',,')[-1]) for x in out if x.startswith('Dialogue')))
convert('assets/subtitles_v5k_zh_win.ass','code/subtitles_vert_zh.ass','universe flight v5k vertical subtitles zh')
convert('assets/subtitles_opening_v5k_zh.ass','code/subtitles_opening_vert_zh.ass','opening vertical zh')
