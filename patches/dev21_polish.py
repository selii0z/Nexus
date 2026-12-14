from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)
# Keep all filters, storage actions and server safeguards intact.
swap('btn("IV ≥ "+minimum,toolbarX(12),toolbarY(54),bw,this::openQuickFilters);','btn("Filtres • "+minimum+"+ IV",toolbarX(12),toolbarY(54),bw,this::openQuickFilters);')
swap('int x=getX(),y=getY(),w=getWidth(),h=getHeight();','int x=getX(),y=getY(),w=getWidth(),h=getHeight();')
swap('(label.startsWith("IV ≥ ")&&minimum>0)','(label.startsWith("Filtres")&&(minimum>0||mask!=0||shiny!=StorageView.Shiny.ALL||sex!=StorageView.Sex.ALL||!nature.isEmpty()||!ability.isEmpty()||!group.isEmpty()))')
swap('if(height>=356)drawTerminalIllustration(g,14,254,108,Math.min(96,height-306));','''int available=height-46-254;
            if(available>=80){
                int ih=Math.min(82,available-31);
                if(ih>=48){
                    drawTerminalIllustration(g,14,254,108,ih);
                    line(g,"STOCKAGE",16,254+ih+6,104,MUTED);
                    meter(g,16,254+ih+18,104,4,data.size(),capacity,ACCENT);
                }
            }''')
swap('if(compact){int middle=x+cardW/3,sx=x+cardW*2/3;g.fill(middle-2,y+2,middle-1,y+18,0xff45616c);g.drawString(font,font.plainSubstrByWidth(nat+" / "+talent,Math.max(1,cardW/3-6)),middle,y+5,0xffb3c9ce,false);for(int j=0;j<6;j++){int ix=sx+j*Math.max(1,(cardW/3-5)/6);g.drawString(font,""+p.ivs().get(j),ix,y+5,p.ivs().get(j)==31?0xff75e4a0:0xffd5e0e5,false);}}','''if(compact){
                int middle=x+cardW/3,sx=x+cardW*2/3,sw=Math.max(1,(cardW/3-5)/6);
                g.fill(middle-2,y+2,middle-1,y+18,0xff45616c);
                line(g,nat+" / "+talent,middle,y+5,cardW/3-6,MUTED);
                for(int j=0;j<6;j++){
                    int ix=sx+j*sw,iv=p.ivs().get(j);
                    if(sw>=14)g.fill(ix,y+3,ix+sw-2,y+16,iv==31?0xff245344:0xff293d49);
                    line(g,""+iv,ix+(sw>=14?2:0),y+5,Math.max(1,sw-3),iv==31?GREEN:TEXT);
                }
            }''')
swap('if(shown.isEmpty()&&!loading)g.drawCenteredString(font,"Aucun Pokémon correspondant",width/2,height/2,0xffc7dce2);','''if((shown.isEmpty()||loading)&&height-top-46>=62){
            int ew=Math.min(290,width-gridX-20),ex=gridX+(width-gridX-ew)/2,ey=top+(height-46-top-60)/2;
            if(ew>40){
                panel(g,ex,ey,ew,60,EDGE);
                drawNavIcon(g,loading?0:8,ex+10,ey+9,ACCENT);
                line(g,loading?"CHARGEMENT DU STOCKAGE":"AUCUN RÉSULTAT",ex+26,ey+10,ew-34,ACCENT);
                line(g,loading?"Synchronisation avec le serveur…":data.isEmpty()?"Le PC ne contient aucun Pokémon.":"Aucun Pokémon ne correspond aux filtres.",ex+10,ey+29,ew-20,TEXT);
                if(!loading&&!data.isEmpty())line(g,"Modifie les critères dans Filtres.",ex+10,ey+43,ew-20,MUTED);
            }
        }''')
swap('g.drawCenteredString(font,font.plainSubstrByWidth(summary.selected()+" sélectionnés | "+summary.protectedCount()+" protégés | "+summary.candidates()+" à trier | "+summary.hidden()+" hors filtre",Math.max(1,width-16)),width/2,height-42,0xff79e4df);','''if(width>=430){
            String[] labels={summary.selected()+" sélectionnés",summary.protectedCount()+" protégés",summary.candidates()+" à trier",summary.hidden()+" hors filtre"};
            int[] colors={ACCENT,GOLD,TEXT,MUTED};
            int bw=Math.min(155,(width-24)/4),bx=(width-4*bw)/2;
            for(int j=0;j<4;j++){
                int xx=bx+j*bw;
                g.fill(xx+1,height-44,xx+bw-1,height-33,0xff223643);
                String label=font.plainSubstrByWidth(labels[j],bw-8);
                g.drawString(font,label,xx+(bw-font.width(label))/2,height-43,colors[j],false);
            }
        }else g.drawCenteredString(font,font.plainSubstrByWidth(summary.selected()+" sélectionnés | "+summary.protectedCount()+" protégés | "+summary.candidates()+" à trier | "+summary.hidden()+" hors filtre",Math.max(1,width-16)),width/2,height-42,ACCENT);''')
# Make selection and filter scope unambiguous in the footer, without changing operation semantics.
swap('Gauche : sélectionner / droit : favori / milieu : fiche','Clic gauche : sélectionner • droit : favori • molette : fiche')
swap('int countY=hh>=43?yy+hh-19:yy+17;', 'int countY=hh>=43?yy+hh-19:yy+17;')
# Ensure the quick filters' last row cannot overlap the footer at short GUI scales.
swap('if(height>=280){\n            field("Nature"', 'if(height>=260){\n            field("Nature"')
swap('if(height>=280)line(g,"NATURE / TALENT / GROUPE D’ŒUFS"', 'if(height>=260)line(g,"NATURE / TALENT / GROUPE D’ŒUFS"')
# Highlight exact IV chips, not merely the number of perfect stats.
swap('g.fill(sx,y+41,sx+Math.max(1,sw-2),y+46,p.ivs().get(j)==31?GREEN:0xff405766);','''int iv=p.ivs().get(j),color=iv==31?GREEN:iv>=25?0xff819c8c:0xff405766;
                    g.fill(sx,y+41,sx+Math.max(1,sw-2),y+46,color);''')
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-dev20','0.1.0-dev21'))
print('NEXUS DEV21 visual polish applied')
