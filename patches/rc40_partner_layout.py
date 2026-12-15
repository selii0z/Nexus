from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1,f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# Compact but fully contained thumbnails and held item icons.
swap('PARENT_PICK_STEP=36,PARTNER_STEP=30;','PARENT_PICK_STEP=36,PARTNER_STEP=22;')
# Collapse only the probability panel on demand, leaving parent selection and
# comparison visible. This gives many more partner rows without another screen.
swap('private int breedBand(){return height>=365&&width>=440?140:height>=340&&width>=440?106:0;}',
     '''private boolean showBreedOdds=true;
    private int breedBand(){
        if(height<340||width<440)return 0;
        if(!showBreedOdds)return 20;
        return height>=365?140:106;
    }
    private void toggleBreedOdds(){
        showBreedOdds=!showBreedOdds;partnerPage=0;rebuildWidgets();
    }''')
swap('if(!genetics||parentPicker!=0||profilesOpen||breedBand()==0)',
     'if(!genetics||parentPicker!=0||profilesOpen||breedBand()==0||!showBreedOdds)')
swap('''        panel(g,12,y,w,breedBand()-3,EDGE);
        line(g,"PROBABILITÉS PAR ŒUF • OBJETS SIMULÉS, AUCUNE MODIFICATION",18,y+4,w-12,ACCENT);''',
     '''        panel(g,12,y,w,breedBand()-3,EDGE);
        if(!showBreedOdds)return;
        line(g,"PROBABILITÉS PAR ŒUF • OBJETS SIMULÉS",18,y+4,Math.max(1,w-165),ACCENT);''')
swap('''        simButtonA=simButtonB=null;
        if(breedBand()>0){
            int bw=Math.max(1,(width-44)/2),y=174+geneticsShift()+16;''',
     '''        simButtonA=simButtonB=null;
        if(breedBand()>0){
            int yy=174+geneticsShift();
            if(showBreedOdds)btn("Agrandir liste",width-144,yy,130,this::toggleBreedOdds);
            else btn("Afficher les probabilités de reproduction",12,yy,width-24,this::toggleBreedOdds);
        }
        if(breedBand()>0&&showBreedOdds){
            int bw=Math.max(1,(width-44)/2),y=174+geneticsShift()+20;''')
# Move the item buttons a little down to avoid touching collapse button.
# Top item row ends at y+40; first probability text begins at y+42.
swap('lx,y+39,w-12,GREEN);','lx,y+41,w-12,GREEN);')
# Use the exact same pitch for the panel and row hit targets.
swap('panel(g,12,y,width-24,15,c.pokemon().id().equals(geneticB)?ACCENT:EDGE);',
     'panel(g,12,y,width-24,PARTNER_STEP-1,c.pokemon().id().equals(geneticB)?ACCENT:EDGE);')
swap('portraitAt(g,c.pokemon(),15,y+1,1.625f);','portraitAt(g,c.pokemon(),15,y+1,1.125f);')
swap('genderIcon(g,c.pokemon(),45,y+9);','genderIcon(g,c.pokemon(),39,y+6);')
swap('line(g,label,57,y+9,Math.max(1,ix-63),c.pokemon().perfect()==6?GREEN:TEXT);',
     'line(g,label,51,y+6,Math.max(1,ix-57),c.pokemon().perfect()==6?GREEN:TEXT);')
swap('drawHeldPreview(g,c.pokemon(),ix,y+5,itemW-4,mx,my);',
     'drawHeldPreview(g,c.pokemon(),ix,y+1,itemW-4,mx,my);')
# Page count must correspond to the same full rows that fit before footer.
swap('private int partnerRows(){return Math.max(1,(height-204-geneticsShift()-breedBand())/PARTNER_STEP);}',
     '''private int partnerRows(){
        return Math.max(1,(height-204-geneticsShift()-breedBand())/PARTNER_STEP);
    }''')
# Avoid off-by-one gaps on click: a click must land within a visible row.
swap('int row=(int)(y-186-geneticsShift()-breedBand())/PARTNER_STEP',
     'int row=(int)(y-186-geneticsShift()-breedBand())/PARTNER_STEP')
# Retain a meaningful label even when the list is paginated.
s=s.replace('"Partenaires estimés : "+','"Partenaires compatibles estimés : "+')
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc39','0.1.0-rc40'))
print('NEXUS RC40: partner row height corrected; compact icons and collapsible odds panel')
