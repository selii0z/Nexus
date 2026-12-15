from pathlib import Path
import sys,re
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)
a=s.index('    private void initQuickFilters(){')
b=s.index('    private boolean scrollingBar',a)
old=s[a:b]
# Preserve exact enum names already resolved by the previous patch.
vals=re.search(r'var vals=new StorageView.Shiny\[\]\{[^}]+\};',old).group(0)
sexes=re.search(r'var sexes=new StorageView.Sex\[\]\{[^}]+\};',old).group(0)
new='''    private boolean wideFilters(){return width>=560||(height<235&&width>=360);}
    private int filterStep(){return wideFilters()?Math.max(34,Math.min(49,(height-80)/3)):Math.max(32,Math.min(40,(height-72)/4));}
    private int filterX(int group){return wideFilters()?12+(group%2)*((width-20)/2):12;}
    private int filterY(int group){return 52+(wideFilters()?group/2:group)*filterStep();}
    private int filterWidth(int group){return wideFilters()?(width-28)/2:width-24;}
    private boolean extraFilterFields(){return filterY(4)+42<=height-18;}
    private void filterChoice(String label,int group,int index,int count,Runnable action){
        int w=filterWidth(group),bw=(w-12-(count-1)*3)/count;
        if(bw<1)return;
        btn(label,filterX(group)+6+index*(bw+3),filterY(group)+12,bw,action);
    }
    private void initQuickFilters(){
        btn("Afficher les Pokémon",12,29,Math.min(145,(width-28)/2),this::closeQuickFilters);
        btn("Réinitialiser",width-112,29,100,this::resetSearchFilters);
        for(int i=0;i<7;i++){final int value=i;filterChoice((minimum==i?"✓ ":"")+i,0,i,7,()->{minimum=value;apply(true);rebuildWidgets();});}
        for(int i=0;i<6;i++){final int index=i;filterChoice(((mask&(1<<i))!=0?"✓ ":"")+LABELS[i],1,i,6,()->{mask^=1<<index;apply(true);rebuildWidgets();});}
        String[] sl={"Tous","Shiny","Non shiny"};
        VALS
        for(int i=0;i<3;i++){final int k=i;filterChoice((shiny==vals[k]?"✓ ":"")+sl[k],2,i,3,()->{shiny=vals[k];apply(true);rebuildWidgets();});}
        SEXES
        String[] names={"Tous","Mâle","Femelle","Asexué"};
        for(int i=0;i<4;i++){final int k=i;filterChoice((sex==sexes[k]?"✓ ":"")+names[k],3,i,4,()->{sex=sexes[k];apply(true);rebuildWidgets();});}
        if(extraFilterFields()){
            int w=(width-40)/3,y=filterY(4)+16;
            field("Nature",nature,18,y,w,v->nature=v);
            field("Talent",ability,20+w,y,w,v->ability=v);
            field("Groupe œuf",group,22+w*2,y,w,v->group=v);
        }
    }
    private void renderQuickFilters(GuiGraphics g,int mx,int my,float delta){
        sectionHeader(g,"FILTRES RAPIDES","");
        String[] labels={"IV parfaits minimum","Statistiques exigées à 31","Chromatique","Sexe"};
        for(int i=0;i<4;i++){
            int x=filterX(i),y=filterY(i),w=filterWidth(i);
            panel(g,x,y,w,Math.min(36,filterStep()-1),EDGE);
            line(g,labels[i],x+6,y+3,w-12,ACCENT);
        }
        if(extraFilterFields()){
            int y=filterY(4);
            panel(g,12,y,width-24,39,EDGE);
            line(g,"NATURE / TALENT / GROUPE D’ŒUFS",18,y+4,width-36,ACCENT);
        }
        sectionFooter(g,shown.size()+" résultat(s) sur "+data.size()+" • filtres cumulables");
        super.render(g,mx,my,delta);
    }
'''.replace('VALS',vals).replace('SEXES',sexes)
s=s[:a]+new+s[b:]
# Use the native sex symbols inside the choice buttons, with text fallback.
swap('boolean wallpaperIcon=!nav&&label.startsWith("Fond : ")&&w>=75;', '''boolean wallpaperIcon=!nav&&label.startsWith("Fond : ")&&w>=75;
            boolean sexIcon=quickFiltersOpen&&w>=52&&(label.endsWith("Mâle")||label.endsWith("Femelle"));''')
swap('Math.max(1,w-(nav||filterIcon||wallpaperIcon?25:8))','Math.max(1,w-(nav||filterIcon||wallpaperIcon?25:sexIcon?17:8))')
swap('g.drawString(font,text,nav||filterIcon||wallpaperIcon?x+23:x+(w-font.width(text))/2,y+(h-8)/2,color,false);','''if(sexIcon){
                int left=x+(w-font.width(text)-9)/2;
                g.blit(label.endsWith("Mâle")?MALE_ICON:FEMALE_ICON,left,y+6,0f,0f,6,8,6,8);
                g.drawString(font,text,left+9,y+(h-8)/2,color,false);
            }else g.drawString(font,text,nav||filterIcon||wallpaperIcon?x+23:x+(w-font.width(text))/2,y+(h-8)/2,color,false);''')
# Parent portraits have a taller band only when the GUI can spare that space.
swap('private int partnerRows(){return Math.max(1,(height-204)/16);}','''private int geneticsShift(){return height>=330?30:0;}
    private int partnerRows(){return Math.max(1,(height-204-geneticsShift())/16);}''')
swap('12+i*sw,76,sw-2','12+i*sw,76+geneticsShift(),sw-2')
swap('btn("IV seuls",12,100,w','btn("IV seuls",12,100+geneticsShift(),w')
swap('btn("< Partenaires",14+w,100,w','btn("< Partenaires",14+w,100+geneticsShift(),w')
swap('btn("Partenaires >",16+2*w,100,w','btn("Partenaires >",16+2*w,100+geneticsShift(),w')
swap('panel(g,8,50,width-16,25,EDGE);\n        line(g,an,12,54,width-24,ACCENT);line(g,bn,12,65,width-24,TEXT);','''int shift=geneticsShift(),pw=(width-28)/2;
        if(shift>0&&pw>=100){
            drawGeneticParent(g,a,"A",12,50,pw,52);
            drawGeneticParent(g,b,"B",16+pw,50,pw,52);
        }else{
            panel(g,8,50,width-16,25,EDGE);
            line(g,an,12,54,width-24,ACCENT);line(g,bn,12,65,width-24,TEXT);
        }''')
swap('    private void renderGenetics(GuiGraphics g,int mx,int my,float delta){','''    private void drawGeneticParent(GuiGraphics g,PokemonRow p,String tag,int x,int y,int w,int h){
        panel(g,x,y,w,h,EDGE);
        g.fill(x+4,y+4,x+48,y+48,0xff14191b);
        textureRegion(g,PC_PORTRAIT,x+4,y+4,44,44,0,0,66,66,66,66);
        if(p==null){
            line(g,"PARENT "+tag,x+54,y+7,w-60,ACCENT);
            line(g,"Aucun Pokémon",x+54,y+21,w-60,MUTED);return;
        }
        if(models)portraitAt(g,p,x+6,y+6,40/16f);
        genderIcon(g,p,x+40,y+6);
        if(p.shiny())drawNavIcon(g,9,x+5,y+5,GOLD);
        line(g,tag+" / "+name(p),x+54,y+6,w-60,p.shiny()?GOLD:ACCENT);
        line(g,p.perfect()+"/6 IV • "+p.total()+"/186",x+54,y+18,w-60,p.perfect()==6?GREEN:TEXT);
        line(g,localized("nature",p.nature()),x+54,y+30,w-60,MUTED);
        line(g,localized("ability",p.ability()),x+54,y+41,w-60,TEXT);
    }
    private void renderGenetics(GuiGraphics g,int mx,int my,float delta){''')
swap('12,124,0xff79e4df,false);','12,124+shift,0xff79e4df,false);')
swap('panel(g,x,135,sw-3,23,color);line(g,LABELS[i],x+4,138,sw-10,MUTED);\n                line(g,a.ivs().get(i)+" / "+b.ivs().get(i),x+4,148,sw-10,color);','''panel(g,x,135+shift,sw-3,23,color);
                line(g,LABELS[i],x+4,138+shift,sw-10,(geneticMask&(1<<i))!=0?ACCENT:MUTED);
                int av=a.ivs().get(i),bv=b.ivs().get(i),half=(sw-9)/2;
                if(half>=12){
                    g.fill(x+4,147+shift,x+4+half,157+shift,av==31?0xff245344:0xff2e3b43);
                    g.fill(x+5+half,147+shift,x+5+2*half,157+shift,bv==31?0xff245344:0xff2e3b43);
                    String va=""+av,vb=""+bv;
                    g.drawString(font,va,x+4+(half-font.width(va))/2,148+shift,av==31?GREEN:TEXT,false);
                    g.drawString(font,vb,x+5+half+(half-font.width(vb))/2,148+shift,bv==31?GREEN:TEXT,false);
                }else line(g,av+" / "+bv,x+4,148+shift,sw-10,color);''')
swap('12,161,0xff79e4df,false);','12,161+shift,0xff79e4df,false);')
swap('12,174,0xffc7dce2,false);','12,174+shift,0xffc7dce2,false);')
swap('int y=186+i*16;if(y+15>height-18)break;','int y=186+shift+i*16;if(y+15>height-18)break;')
swap('String label=name(c.pokemon())+" | "+c.pokemon().gender()+" | "+c.pokemon().perfect()+" IV | couverture "+c.comparison().targetCoverage()+"/"+Integer.bitCount(geneticMask)+" | doubles "+c.comparison().targetBoth();g.drawString(font,font.plainSubstrByWidth(label,width-32),16,y+3,0xffc7dce2,false);','''genderIcon(g,c.pokemon(),17,y+3);
            String label=name(c.pokemon())+" | "+c.pokemon().perfect()+"/6 IV | couverture "+c.comparison().targetCoverage()+"/"+Integer.bitCount(geneticMask)+" | doubles "+c.comparison().targetBoth();
            line(g,label,28,y+3,width-48,c.pokemon().perfect()==6?GREEN:TEXT);''')
swap('y>=186&&y<height-18){int row=(int)(y-186)/16','y>=186+geneticsShift()&&y<height-18){int row=(int)(y-186-geneticsShift())/16')
# Keep the visual labels honest: compatibility is an estimate, not guaranteed inheritance.
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc8','0.1.0-rc9'))
print('NEXUS RC9 responsive filter and genetics panels applied')
