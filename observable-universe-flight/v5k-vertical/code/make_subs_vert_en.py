import re
def parse(t):
    h,m,s=t.split(':'); return int(h)*3600+int(m)*60+float(s)
def fmt(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
def convert(inp,outp,title,fontsize=28):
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
Style: Default,Microsoft YaHei,{fontsize},&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,3,2,2,36,36,64,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"""]
    for a,b,text in cues:
        out.append(f"Dialogue: 0,{fmt(a)},{fmt(b)},Default,,0,0,0,,{text}")
    open(outp,'w',encoding='utf-8').write('\n'.join(out)+'\n')
    print(outp,len(cues),'maxlen',max(len(c[2]) for c in cues))
if __name__=='__main__':
    convert('assets/subtitles_v5k_en_win.ass',
            'code/subtitles_vert_en.ass',
            'universe flight v5k vertical subtitles en')
    convert('assets/subtitles_opening_v5k_en.ass',
            'code/subtitles_opening_vert_en.ass',
            'opening vertical en')
