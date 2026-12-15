from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# Remove the permanent bevel from routine controls. Destructive controls still
# have an unmistakable red background. Focus and selection remain visible.
swap('''g.fill(x,y,x+w,y+h,0xff12191c);g.fill(x+1,y+1,x+w-1,y+h-1,edge);
            if(w>=6&&h>=6){
                g.fill(x+2,y+2,x+w-2,y+h-2,fill);
                g.fill(x+2,y+2,x+w-2,y+3,hot?0xff739b9d:chosen?0xff5d9392:danger?0xff75434a:0xff506068);
                g.fill(x+2,y+h-3,x+w-2,y+h-2,0xff121e24);
            }''','''boolean navControl=gridX>12&&x==14&&w==108&&y>=52&&y<=228
                &&!jumpOpen&&!quickFiltersOpen&&!viewsOpen&&!smartOpen&&!teamOpen
                &&!detailsOpen&&!profilesOpen&&!genetics&&!organizing;
            if(danger){
                softTile(g,x,y,w,h,0xff78464d);
                softTile(g,x+1,y+1,w-2,h-2,hot?0xff74444b:0xff493039);
            }else if(navControl){
                if(chosen||hot)softTile(g,x,y,w,h,chosen?0xff2e555b:0xff263c42);
                if(chosen)g.fill(x+2,y+4,x+4,y+h-4,ACCENT);
            }else{
                softTile(g,x,y,w,h,chosen?0xff31595e:hot?0xff30484f:0xff233238);
                if(chosen)g.fill(x+5,y+h-2,x+w-5,y+h-1,ACCENT);
            }''')
swap('boolean nav=gridX>12&&x==14&&w==108&&y>=52&&y<=228&&!smartOpen&&!teamOpen&&!detailsOpen&&!profilesOpen&&!genetics&&!organizing;',
     'boolean nav=navControl;')
# Ensure no portrait is drawn over its name. Maintain a generous clear stage
# and make visual marks slightly more distinct against the continuous backdrop.
swap('int size=Math.min(56,w-24);','int size=Math.min(52,w-24);')
swap('int c=perfect?GREEN:0xff566b70;','int c=perfect?GREEN:0xff4b6269;')
swap('g.drawString(font,title,center-font.width(title)/2,y+59,p.shiny()?GOLD:TEXT,false);',
     'g.drawString(font,title,center-font.width(title)/2,y+60,p.shiny()?GOLD:TEXT,false);')
# Avoid placing the pointer over the portrait, instead add a short hover
# marker alongside the level.
swap('if(hover)g.blit(pcTexture("pc_pointer"),center-5,y+1,0f,0f,11,8,11,8);',
     'if(hover)g.fill(center-8,y+1,center+8,y+2,ACCENT);')
# Soften the party display without changing its layout or click hitboxes.
swap('panel(g,xx,yy,cw-2,ch-2,teamSlot==i?ACCENT:0xff41494c);',
     'softTile(g,xx,yy,cw-2,ch-2,teamSlot==i?0xff345a60:0xff203138);')
# The inspector already works well; keep its values and exact layout. Only
# reduce row backgrounds, retaining the green perfect-IV highlight.
swap('g.fill(xx,ry-1,xx+sw-2,ry+10,iv==31?0xff26473c:0xff26353c);',
     'if(iv==31)softTile(g,xx,ry-1,sw-2,11,0xff26473c);')
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc18','0.1.0-rc19'))
print('NEXUS RC19 lighter controls, party panels and inspection rows applied')
