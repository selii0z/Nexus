from pathlib import Path
import math,struct,zlib,sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# Density is a personal display preference, independent of the actual PC size.
swap('private boolean prefsLoaded=false,prefsWritable=true;',
     'private boolean prefsLoaded=false,prefsWritable=true,denseGallery=false;')
swap('nativeProfiles=Boolean.parseBoolean(props.getProperty("nativeProfiles","true"));',
     'nativeProfiles=Boolean.parseBoolean(props.getProperty("nativeProfiles","true"));\n            denseGallery=Boolean.parseBoolean(props.getProperty("denseGallery","false"));')
swap('props.setProperty("nativeProfiles",""+nativeProfiles);',
     'props.setProperty("nativeProfiles",""+nativeProfiles);props.setProperty("denseGallery",""+denseGallery);')
swap('private int rowHeight(){return compact?24:switch(gridMode){case 1->82;case 2->54;default->82;};}',
     'private int rowHeight(){return compact?24:switch(gridMode){case 1->82;case 2->54;default->denseGallery?64:82;};}')
swap('private int preferredCardWidth(){return switch(gridMode){case 1->154;case 2->64;default->92;};}',
     'private int preferredCardWidth(){return switch(gridMode){case 1->154;case 2->64;default->denseGallery?66:92;};}')
swap('int w=Math.max(1,(width-28)/2),h=Math.max(24,Math.min(94,(height-124)/2-4));',
     '''int densityW=Math.max(1,(width-28)/2);
        btn((!denseGallery?"✓ ":"")+"Taille standard",12,53,densityW,()->{denseGallery=false;scroll=0;saveDisplayPrefs();rebuildWidgets();});
        btn((denseGallery?"✓ ":"")+"Taille compacte",16+densityW,53,densityW,()->{denseGallery=true;scroll=0;saveDisplayPrefs();rebuildWidgets();});
        int w=Math.max(1,(width-28)/2),h=Math.max(20,Math.min(94,(height-148)/2-4));''')
swap('int x=12+(i%2)*(w+4),y=56+(i/2)*(h+4);','int x=12+(i%2)*(w+4),y=80+(i/2)*(h+4);')
# Replace the stair-step shapes with alpha-covered high resolution corner textures.
a=s.index('    private void softTile(')
b=s.index('    private void drawCollectionCard(',a)
s=s[:a]+'''    private static ResourceLocation smoothTexture(int color){
        return ResourceLocation.fromNamespaceAndPath("nexus","textures/gui/smooth/"+Integer.toHexString(color)+".png");
    }
    private void softTile(GuiGraphics g,int x,int y,int w,int h,int color){
        if(w<=0||h<=0)return;
        int r=Math.min(4,Math.min(w,h)/2);
        if(r<1){g.fill(x,y,x+w,y+h,color);return;}
        var texture=smoothTexture(color);
        int q=16,t=32;
        // The middle and sides are non-overlapping, so translucent fills
        // don't darken along seams. Corners are rendered at physical GUI scale.
        if(w>2*r)g.fill(x+r,y,x+w-r,y+h,color);
        if(h>2*r){
            g.fill(x,y+r,x+r,y+h-r,color);
            g.fill(x+w-r,y+r,x+w,y+h-r,color);
        }
        textureRegion(g,texture,x,y,r,r,0,0,q,q,t,t);
        textureRegion(g,texture,x+w-r,y,r,r,q,0,q,q,t,t);
        textureRegion(g,texture,x,y+h-r,r,r,0,q,q,q,t,t);
        textureRegion(g,texture,x+w-r,y+h-r,r,r,q,q,q,q,t,t);
    }
    private void ivDot(GuiGraphics g,int x,int y,boolean perfect){
        textureRegion(g,smoothTexture(perfect?GREEN:0xff4b6269),x,y,5,5,0,0,32,32,32,32);
    }
    private static final ResourceLocation HIDDEN_STAR=ResourceLocation.fromNamespaceAndPath("nexus","textures/gui/smooth/hidden_star.png");
    private void abilityLine(GuiGraphics g,String value,int x,int y,int w,boolean hidden){
        if(!hidden){line(g,value,x,y,w,TEXT);return;}
        String display=font.plainSubstrByWidth(value,Math.max(1,w-12));
        g.drawString(font,display,x,y,TEXT,false);
        textureRegion(g,HIDDEN_STAR,x+font.width(display)+3,y,9,9,0,0,36,36,36,36);
    }
'''+s[b:]
swap('''        if(selected||hover)softTile(g,x+3,y+1,w-6,rowHeight()-6,selected?0xb03d777b:0x604a777b);''',
     '''        if(selected||hover)softTile(g,x+2,y+1,w-4,rowHeight()-6,selected?0xb03d777b:0x604a777b);
        int titleY=denseGallery?46:60,scoreY=denseGallery?55:70;''')
swap('int size=Math.min(52,w-24);','int size=Math.min(denseGallery?38:52,w-(denseGallery?18:24));')
swap('''            int radius=Math.min(19,Math.max(8,(size-8)/2));
            if(wallpaperIndex==0){
                g.fill(center-radius+5,y+52,center+radius-5,y+58,0x3910181b);
                g.fill(center-radius+2,y+53,center-radius+5,y+57,0x3910181b);
                g.fill(center+radius-5,y+53,center+radius-2,y+57,0x3910181b);
                g.fill(center-radius,y+54,center-radius+2,y+56,0x3910181b);
                g.fill(center+radius-2,y+54,center+radius,y+56,0x3910181b);
            }''','''            int radius=Math.min(19,Math.max(8,(size-8)/2));
            if(wallpaperIndex==0)softTile(g,center-radius,y+titleY-8,radius*2,5,0x3910181b);''')
swap('if(p.favorite())drawNavIcon(g,9,x+w-15,y+30,ACCENT);','if(p.favorite())drawNavIcon(g,9,x+w-15,y+(denseGallery?26:30),ACCENT);')
swap('if(selected)g.drawString(font,"✓",x+6,y+32,ACCENT,false);','if(selected)g.drawString(font,"✓",x+6,y+(denseGallery?29:32),ACCENT,false);')
swap('g.drawString(font,title,center-font.width(title)/2,y+60,p.shiny()?GOLD:TEXT,false);','g.drawString(font,title,center-font.width(title)/2,y+titleY,p.shiny()?GOLD:TEXT,false);')
swap('int dotWidth=5,step=7,groupWidth=5*step+dotWidth+6+scoreWidth;','int dotWidth=5,step=denseGallery?6:7,groupWidth=5*step+dotWidth+4+scoreWidth;')
swap('if(groupWidth<=w-8){','if(groupWidth<=w-2){')
swap('ivDot(g,left+j*step,y+72,p.ivs().get(j)==31);','ivDot(g,left+j*step,y+scoreY+2,p.ivs().get(j)==31);')
swap('g.drawString(font,score,left+5*step+dotWidth+6,y+70,scoreColor,false);','g.drawString(font,score,left+5*step+dotWidth+4,y+scoreY,scoreColor,false);')
swap('g.drawCenteredString(font,score,center,y+70,scoreColor);','g.drawCenteredString(font,score,center,y+scoreY,scoreColor);')
# Both green highlights mentioned in the feedback: the scrollbar and IV rows.
swap('g.fill(scrollX(),top,scrollX()+3,top+track,0xff2e3b43);','softTile(g,scrollX(),top,4,track,0xff2e3b43);')
swap('g.fill(scrollX(),top+offset,scrollX()+3,top+offset+thumb,ACCENT);','softTile(g,scrollX(),top+offset,4,thumb,ACCENT);')
swap('if(iv==31)softTile(g,xx,ry-1,sw-2,11,0xff26473c);','if(iv==31)softTile(g,xx+sw-24,ry-1,21,11,0xff26473c);')
# A single subtle header, not a low-resolution texture stretched across a panel.
a=s.index('    private void pcHeader(')
b=s.index('    private void nativeScreenGlow(',a)
s=s[:a]+'''    private void pcHeader(GuiGraphics g,int x,int y,int w,int h){
        if(w<8||h<8)return;
        softTile(g,x,y,w,h,0xff27383d);
    }
'''+s[b:]
swap('line(g,"Talent : "+localized("ability",p.ability()),x+6,info,w-12,TEXT);','abilityLine(g,"Talent : "+localized("ability",p.ability()),x+6,info,w-12,p.hiddenTalent());')
swap('line(g,localized("ability",p.ability()),x+6,info+10,w-12,TEXT);','abilityLine(g,localized("ability",p.ability()),x+6,info+10,w-12,p.hiddenTalent());')
swap('line(g,"Talent : "+localized("ability",d.ability()),tx,101+dy,tw,TEXT);','abilityLine(g,"Talent : "+localized("ability",d.ability()),tx,101+dy,tw,d.talent()==PokemonDetails.Talent.HIDDEN);')
swap('line(g,localized("ability",p.ability()),x+54,y+41,w-60,TEXT);','abilityLine(g,localized("ability",p.ability()),x+54,y+41,w-60,p.hiddenTalent());')
p.write_text(s)

# Propagate the authoritative talent classification in the immutable snapshot.
# Keep the old constructor for core tests and any non-network callers.
p=root/'src/main/java/fr/nexus/core/PokemonRow.java'
s=p.read_text()
swap('List<String> aspects, String folder) {','List<String> aspects, String folder, boolean hiddenTalent) {')
swap('    public int perfect(){','''    public PokemonRow(UUID id,int box,int slot,String speciesKey,String fallback,int level,String gender,boolean shiny,List<Integer> ivs,String nature,String ability,List<String> eggGroups,boolean favorite,String speciesId,List<String> aspects,String folder){
        this(id,box,slot,speciesKey,fallback,level,gender,shiny,ivs,nature,ability,eggGroups,favorite,speciesId,aspects,folder,false);
    }
    public int perfect(){''')
p.write_text(s)
p=root/'src/main/java/fr/nexus/Nexus.java'
s=p.read_text()
swap('e.registrar("13")','e.registrar("14")')
swap('    private static PokemonDetails describe(Pokemon p){\n        boolean normal=false,hidden=false;',
     '    private static PokemonDetails.Talent talentType(Pokemon p){\n        boolean normal=false,hidden=false;')
swap('        var held=p.heldItem();Component item=','''        return PokemonDetails.classify(normal,hidden,p.getAbility().getForced());
    }
    private static PokemonDetails describe(Pokemon p){
        var held=p.heldItem();Component item=''')
swap('bounded(p.getAbility().getName()),PokemonDetails.classify(normal,hidden,p.getAbility().getForced()),','bounded(p.getAbility().getName()),talentType(p),')
swap('organization.folder(p.getUuid())));','organization.folder(p.getUuid()),talentType(p)==PokemonDetails.Talent.HIDDEN));')
swap('b.writeUtf(row.folder(),32);}','b.writeUtf(row.folder(),32);b.writeBoolean(row.hiddenTalent());}')
swap('speciesId,aspects,b.readUtf(32)));','speciesId,aspects,b.readUtf(32),b.readBoolean()));')
p.write_text(s)

# Generate original RGBA anti-aliased shape textures with only Python stdlib.
# 4x source pixels per GUI unit, with subpixel coverage; no external font/image.
out=root/'src/main/resources/assets/nexus/textures/gui/smooth'
out.mkdir(parents=True,exist_ok=True)
def png(path,w,h,pixel):
    def chunk(tag,data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data)&0xffffffff)
    data=b''.join(b'\0'+bytes(v for x in range(w) for v in pixel(x,y)) for y in range(h))
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(data,9))+chunk(b'IEND',b''))
def coverage(x,y,predicate):
    return sum(predicate(x+(i+.5)/4,y+(j+.5)/4) for i in range(4) for j in range(4))/16
colors={0xff78464d,0xff74444b,0xff493039,0xff2e555b,0xff263c42,0xff31595e,0xff30484f,0xff233238,0xff345a60,0xff203138,0xff26473c,0xb03d777b,0x604a777b,0x3910181b,0xff4b6269,0xff75e4a0,0xff79e4df,0xff2e3b43,0xff27383d}
# Resolve palette constants from current code so the texture filenames match.
import re
client=(root/'src/main/java/fr/nexus/client/NexusScreen.java').read_text()
for name in ['GREEN','ACCENT']:
    m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+)',client)
    if m:colors.add(int(m.group(1),16))
for c in colors:
    a=(c>>24)&255;r=(c>>16)&255;g=(c>>8)&255;b=c&255
    def pix(x,y):
        cov=coverage(x,y,lambda xx,yy:(xx-16)**2+(yy-16)**2<=16**2)
        return r,g,b,round(a*cov)
    png(out/f'{c:x}.png',32,32,pix)
verts=[(18+math.cos(-math.pi/2+i*math.pi/5)*(16 if i%2==0 else 7.5),18+math.sin(-math.pi/2+i*math.pi/5)*(16 if i%2==0 else 7.5)) for i in range(10)]
def inside(x,y):
    result=False
    for i,(ax,ay) in enumerate(verts):
        bx,by=verts[(i+1)%10]
        if (ay>y)!=(by>y) and x<(bx-ax)*(y-ay)/(by-ay)+ax:result=not result
    return result
png(out/'hidden_star.png',36,36,lambda x,y:(255,211,113,round(255*coverage(x,y,inside))))
# Confirm the classification is retained by the row and constructor defaults.
q=root/'tests/HiddenTalentTest.java'
q.write_text('''import fr.nexus.core.*;
import java.util.*;
public class HiddenTalentTest{
    public static void main(String[] args){
        var id=UUID.randomUUID();
        var ivs=List.of(31,31,31,31,31,31);
        var row=new PokemonRow(id,0,0,"","Test",1,"MALE",false,ivs,"","",List.of(),false,"",List.of(),"",true);
        var normal=new PokemonRow(id,0,0,"","Test",1,"MALE",false,ivs,"","",List.of(),false,"",List.of(),"");
        assert row.hiddenTalent()&&!normal.hiddenTalent()&&!row.equals(normal);
        assert PokemonDetails.classify(false,true,false)==PokemonDetails.Talent.HIDDEN;
        assert PokemonDetails.classify(true,true,false)==PokemonDetails.Talent.UNKNOWN;
        assert PokemonDetails.classify(false,true,true)==PokemonDetails.Talent.UNKNOWN;
    }
}
''')
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc20','0.1.0-rc21'))
print('NEXUS RC21 two gallery densities, antialiased graphics and authoritative hidden talent indicator applied')
