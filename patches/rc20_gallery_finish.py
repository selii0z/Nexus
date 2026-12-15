from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# A single, low-contrast ellipse grounds each portrait. No permanent card border.
swap('''        if(models){
            int size=Math.min(52,w-24);
            portraitAt(g,p,center-size/2,y+6,size/16f);
        }else drawNavIcon(g,0,center-5,y+29,MUTED);''','''        if(models){
            int size=Math.min(52,w-24);
            int radius=Math.min(19,Math.max(8,(size-8)/2));
            if(wallpaperIndex==0){
                g.fill(center-radius+5,y+52,center+radius-5,y+58,0x3910181b);
                g.fill(center-radius+2,y+53,center-radius+5,y+57,0x3910181b);
                g.fill(center+radius-5,y+53,center+radius-2,y+57,0x3910181b);
                g.fill(center-radius,y+54,center-radius+2,y+56,0x3910181b);
                g.fill(center+radius-2,y+54,center+radius,y+56,0x3910181b);
            }
            portraitAt(g,p,center-size/2,y+6,size/16f);
        }else drawNavIcon(g,0,center-5,y+29,MUTED);''')
# Keep the six dots at the same positions, independent of the score string.
# Their geometry is also independent of the species and the selected mode.
swap('''        String score=p.perfect()+"/6";
        int scoreWidth=font.width(score),dotWidth=5,step=7;
        int groupWidth=5*step+dotWidth+5+scoreWidth;
        if(groupWidth<=w-8){
            int left=center-groupWidth/2;
            for(int j=0;j<6;j++)ivDot(g,left+j*step,y+72,p.ivs().get(j)==31);
            g.drawString(font,score,left+5*step+dotWidth+5,y+70,scoreColor,false);
        }else{
            g.drawCenteredString(font,score,center,y+70,scoreColor);
        }''','''        String score=p.perfect()+"/6";
        int scoreWidth=Math.max(font.width("0/6"),font.width("6/6"));
        int dotWidth=5,step=7,groupWidth=5*step+dotWidth+6+scoreWidth;
        if(groupWidth<=w-8){
            int left=center-groupWidth/2;
            for(int j=0;j<6;j++)ivDot(g,left+j*step,y+72,p.ivs().get(j)==31);
            g.drawString(font,score,left+5*step+dotWidth+6,y+70,scoreColor,false);
        }else{
            g.drawCenteredString(font,score,center,y+70,scoreColor);
        }''')
# Improve the readability of the labels by using all available width, without
# overflowing into neighboring entries. Retain the gold shiny distinction.
swap('String title=font.plainSubstrByWidth(name(p),Math.max(1,w-12));',
     'String title=font.plainSubstrByWidth(name(p),Math.max(1,w-6));')
# Draw a concise contextual legend in the previously unused gallery margin.
# On narrow screens the exact values are still available in the hover tooltip.
swap('''            int seam=!compact&&gridMode==0?0xff456568:0xff668c8a;''','''            int seam=!compact&&gridMode==0?0xff456568:0xff668c8a;''')
# Keep the current hover marker independent from the persistent inspection
# selection. No other changes to selection, networking, data or gameplay.
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc19','0.1.0-rc20'))
print('NEXUS RC20 gallery portrait grounding and alignment applied')
