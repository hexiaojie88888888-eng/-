from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import subprocess as sp, json, os, tempfile, datetime, shutil
os.chdir(Path(__file__).resolve().parent)
def pick(name,default):
    items=[i for i in Path('替换素材').glob(name+'.*') if i.is_file() and i.suffix.lower() in ('.mp4','.mov','.mkv','.m4v','.webm','.mp3','.wav','.aac','.m4a','.flac')]
    if len(items)>1: raise SystemExit('请只留一份'+name)
    return items[0] if items else Path('默认素材',default+'.mp4')
def probe(p,key):
    data=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams',key+':0','-show_streams','-show_format','-of','json',p]))
    if not data['streams']:raise SystemExit(f'{p} 缺少所需的音轨或画面')
    stream=data['streams'][0]
    return float(stream.get('duration') or data['format']['duration'])
clock=pick('片头','翻页钟与原声')
audio=pick('音频','翻页钟与原声')
main=pick('主镜头','主镜头')
end=pick('片尾','片尾')
from assets import unpack
unpack()
flat=all(p.parent.name=='默认素材' for p in [clock,main,end]) and not all(p.exists() for p in [clock,main,end])
if not audio.exists(): audio=Path('base.mp4')
if flat:
    clock=main=end=Path('base.mp4')
else:
    for p in [clock,main,end]:
        if not p.exists(): raise SystemExit(f'缺少 {p}，请提供片头、主镜头和片尾。')
N=round(probe(audio,'a')*30)
if N<66:raise SystemExit('音频请至少保留 2.2 秒')
lines=[s.strip() for s in Path('字幕.txt').read_text('utf-8-sig').splitlines() if s.strip()]
if not 1<=len(lines)<=3:raise SystemExit('请写 1 至 3 行字幕')
im=Image.new('RGBA',(1904,864));d=ImageDraw.Draw(im)
for size in range(48,17,-1):
    font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Songti.ttc',size,6)
    if max(d.textlength(s,font) for s in lines)<1730:break
else:raise SystemExit('字幕太长，请分行')
for k,s in enumerate(lines):
    d.text((952,432+int((k-(len(lines)-1)/2)*(size+16))),s,font=font,anchor='mm',fill='#fffefa')
s=Image.new('RGBA',im.size,'#081122');s.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(5)).point(lambda x:x*1.8))
s.alpha_composite(im)
def segment(p,count,start,y):
    length=probe(p,'v')
    if p.parent.name=='默认素材' and length*23.97>=start+count:
        return f'trim=start_frame={start}:end_frame={start+count},settb=1/30,setpts=N,crop=1904:864:8:{y}'
    if length*30<count-1:raise SystemExit(f'{p} 太短，至少需要 {count/30:.2f} 秒，请换长一点的镜头')
    return f'setpts=PTS-STARTPTS,fps=30,tpad=stop_mode=clone:stop_duration=0.1,trim=end_frame={count},settb=1/30,setpts=N,scale=1904:864:force_original_aspect_ratio=increase,crop=1904:864,format=yuv420p'
if not flat:
    intro='trim=end_frame=13,setpts=PTS-STARTPTS' if clock.parent.name=='默认素材' else segment(clock,13,0,0)
    body=segment(main,N-38,99,0)
    tail=segment(end,25,88,80)
else:
    if N>164: raise SystemExit('长音频请提供完整的三段替换镜头。')
    intro=body=tail=''
fade=f'fade=in:s=18:n=9:alpha=1,fade=out:s={N-52 if N>=80 else N-43}:n=16:alpha=1'
if N<80:fade='fade=in:s=16:n=6:alpha=1,fade=out:s=23:n=12:alpha=1'
graph=f"""
[0:v]{intro},setsar=1,format=yuv420p[c];
[1:v]{body},eq=saturation=0.58:brightness=-0.025:contrast=0.94,colorbalance=rs=-.012:bs=.047:bm=.06:rm=-.025:bh=.035,setsar=1[m];
[2:v]{tail},eq=saturation=.55:brightness=-.09:contrast=.90,colorbalance=bs=.025:bm=.065:rm=-.024:bh=.055,setsar=1[e];
[c][m][e]concat=n=3:v=1:a=0,fps=30[bg];
[3:v]format=rgba,{fade}[t];
[bg][t]overlay=shortest=1[v]"""
if flat:
    graph=f"[0:v]trim=end_frame={N},setpts=PTS-STARTPTS[bg];[3:v]format=rgba,{fade}[t];[bg][t]overlay=shortest=1[v]"
out=Path('导出' ,datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
out.mkdir(parents=True)
s.save(out/'字幕.png')
ff=['ffmpeg','-loglevel','error','-nostdin']
png=['-loop','1','-framerate','30','-i',out/'字幕.png']
ac=['-c:a','copy'] if audio.parent.name=='默认素材' else ['-c:a','aac','-b:a','192k']
sp.run(ff+['-i',clock,'-i',main,'-i',end]+png+['-i',audio,'-filter_complex',graph,'-map','[v]','-map','4:a:0']+ac+'-c:v libx264 -crf 15 -pix_fmt yuv420p -movflags +faststart -colorspace bt709 -color_trc bt709 -color_primaries bt709'.split()+[out/'真人街景独白.mp4'],check=True)
sp.run(ff+png+['-vf','format=rgba,'+fade,'-frames:v',str(N),'-c:v','qtrle','-pix_fmt','argb',out/'透明字幕.mov'],check=True)
shutil.copy('字幕.txt',out)
print('已生成',out)
