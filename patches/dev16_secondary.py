from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def replace_method(start,end,new):
    global s
    a=s.index(start); b=s.index(end,a)
    s=s[:a]+new+'\n'+s[b:]
def swap(a,b):
    global s
    assert s.count(a)==1, a[:80]
    s=s.replace(a,b,1)
swap('    private void initDetails(){','''    private static final int PANEL=0xff1a2c39, EDGE=0xff345060, ACCENT=0xff79e4df, TEXT=0xffe3eeee, MUTED=0xff9caeb8, GREEN=0xff75e4a0, GOLD=0xffe6be65;
    private void panel(GuiGraphics g,int x,int y,int w,int h,int edge){
        if(w<3||h<3)return;
        g.fill(x,y,x+w,y+h,edge);g.fill(x+1,y+1,x+w-1,y+h-1,PANEL);
    }
    private void meter(GuiGraphics g,int x,int y,int w,int h,int v,int max,int color){
        if(w<=0||h<=0)return;
        g.fill(x,y,x+w,y+h,0xff293d49);
        int n=(int)Math.round(w*Math.max(0,Math.min(1,v/(double)Math.max(1,max))));
        if(n>0)g.fill(x,y,x+n,y+h,color);
    }
    private void sectionHeader(GuiGraphics g,String title,String subtitle){
        g.fill(0,0,width,height,0xff101923);
        g.fill(0,0,width,26,0xff182c39);g.fill(0,25,width,26,EDGE);
        line(g,"N E X U S  /  "+title,12,9,Math.max(1,width-24),ACCENT);
        if(!subtitle.isEmpty())line(g,subtitle,12,55,width-24,MUTED);
    }
    private void sectionFooter(GuiGraphics g,String msg){
        if(height<20)return;
        g.fill(0,height-18,width,height,0xff152530);g.fill(0,height-18,width,height-17,EDGE);
        line(g,msg,12,height-12,width-24,MUTED);
    }
    private void initDetails(){''')
replace_method('    private void renderDetails(', '    private boolean profilesOpen', '''    private void renderDetails(GuiGraphics g,int mx,int my,float delta){
        sectionHeader(g,detailIds.size()==2?"COMPARATEUR PVP":"FICHE POKÉMON","");
        int w=(width-24)/Math.max(1,details.size());
        if(height>74){
            g.enableScissor(0,53,width,height-20);g.pose().pushPose();g.pose().translate(0,-detailScroll,0);
            if(details.isEmpty()){
                panel(g,12,56,width-24,42,EDGE);
                line(g,detailMessage.isEmpty()?"Chargement des données…":detailMessage,20,69,width-40,GOLD);
            }
            for(int i=0;i<details.size();i++){
                var d=details.get(i);var p=geneticRow(d.id());int x=12+i*w,cw=w-5;
                panel(g,x,54,cw,65,p!=null&&p.shiny()?GOLD:EDGE);
                if(p==null){line(g,"Pokémon absent du PC",x+7,63,cw-14,GOLD);continue;}
                line(g,name(p)+"  Nv. "+d.level()+(p.shiny()?" *":""),x+7,63,cw-42,ACCENT);
                if(models)portraitAt(g,p,x+cw-34,59,1.75f);
                line(g,localized("nature",d.nature())+" | "+localized("ability",d.ability()),x+7,76,cw-42,TEXT);
                line(g,"Talent : "+switch(d.talent()){case HIDDEN->"caché";case NORMAL->"normal";case UNKNOWN->"indéterminé";},x+7,88,cw-42,d.talent()==PokemonDetails.Talent.HIDDEN?GOLD:MUTED);
                line(g,"PV "+d.health()+" / "+d.maxHealth(),x+7,100,cw-14,TEXT);
                meter(g,x+7,111,cw-14,4,d.health(),d.maxHealth(),GREEN);
                panel(g,x,123,cw,116,EDGE);
                int sw=Math.max(1,(cw-14)/4);String[] headers={"STAT","IV","EV","RÉEL"};
                for(int j=0;j<4;j++)line(g,headers[j],x+7+j*sw,130,sw-2,MUTED);
                for(int j=0;j<6;j++){
                    int y=142+j*13;g.fill(x+5,y-2,x+cw-5,y+10,j%2==0?0xff233746:0xff1a2c39);
                    line(g,LABELS[j],x+7,y,sw-2,TEXT);
                    if(d.ivs().get(j)==31)g.fill(x+7+sw,y-1,x+5+2*sw,y+9,0xff245344);
                    line(g,""+d.ivs().get(j),x+9+sw,y,sw-4,d.ivs().get(j)==31?GREEN:TEXT);
                    line(g,""+d.evs().get(j),x+7+2*sw,y,sw-2,d.evs().get(j)>=252?ACCENT:TEXT);
                    int color=TEXT;
                    if(details.size()==2){var other=details.get(1-i);if(d.level()==other.level()&&d.stats().get(j)>other.stats().get(j))color=GREEN;}
                    line(g,""+d.stats().get(j),x+7+3*sw,y,sw-2,color);
                }
                line(g,"EV "+d.totalEV()+" / 510",x+7,222,cw-14,ACCENT);meter(g,x+7,233,cw-14,3,d.totalEV(),510,ACCENT);
                panel(g,x,243,cw,87,EDGE);
                line(g,"Objet : "+(d.itemName().isEmpty()?"aucun":trans(d.itemKey(),d.itemName())),x+7,250,cw-14,GOLD);
                line(g,"ATTAQUES",x+7,263,cw-14,ACCENT);
                for(int j=0;j<d.attacks().size();j++){
                    var a=d.attacks().get(j);int y=276+j*12;
                    String pp=a.pp()+"/"+a.maxPp();int pw=font.width(pp);
                    line(g,trans(a.key(),a.name()),x+7,y,cw-pw-20,TEXT);
                    g.drawString(font,pp,x+cw-7-pw,y,MUTED,false);
                }
            }
            g.pose().popPose();g.disableScissor();
        }
        sectionFooter(g,details.size()==2?"Comparaison au niveau actuel • molette pour défiler":"Statistiques réelles • molette pour défiler");
        super.render(g,mx,my,delta);
    }''')
swap('Math.max(0,282-(height-20))','Math.max(0,334-(height-20))')
replace_method('    private void initSmart()', '    private boolean organizing', '''    private int smartTileHeight(){return Math.max(29,Math.min(56,(height-90)/4-4));}
    private int smartAccent(SmartViews.Category c){return switch(c){case SHINY,FAVORITES->GOLD;case PERFECT,GOAL->GREEN;case BREEDERS->0xffb7a0e8;case NEAR_GOAL->0xff83aee2;default->ACCENT;};}
    private void initSmart(){
        int w=Math.max(35,(width-28)/2);
        btn("Retour",12,29,w,()->{smartOpen=false;rebuildWidgets();});
        btn("Objectif suivant",14+w,29,w,()->{selectedGoal=nextProfile(profiles.goals().keySet(),selectedGoal);smartGoal=profiles.goals().get(selectedGoal);smartGoalName=selectedGoal;smartCounts=SmartViews.counts(data,smartGoal);});
        var cats=SmartViews.Category.values();int cols=height<250&&width>=400?4:2; w=Math.max(35,(width-24-(cols-1)*4)/cols);int h=Math.max(27,Math.min(56,(height-90)/((cats.length+cols-1)/cols)-4));
        for(int i=0;i<cats.length;i++){
            var c=cats[i];int x=12+(i%cols)*(w+4),y=68+(i/cols)*(h+4);
            var button=new Button(x,y,w,h,Component.literal(smartLabel(c)),b->selectSmart(c),supplier->supplier.get()){
                @Override protected void renderWidget(GuiGraphics g,int mx,int my,float delta){
                    int xx=getX(),yy=getY(),ww=getWidth(),hh=getHeight(),accent=smartAccent(c);
                    boolean hot=isHoveredOrFocused(),sel=c==smartCategory;
                    panel(g,xx,yy,ww,hh,hot||sel?accent:EDGE);
                    g.fill(xx+1,yy+1,xx+4,yy+hh-1,accent);
                    drawNavIcon(g,categoryIcon(c),xx+8,yy+5,accent);line(g,smartLabel(c),xx+22,yy+6,ww-29,TEXT);
                    String count=""+smartCounts.getOrDefault(c,0);
                    int countY=hh>=43?yy+hh-19:yy+17;
                    g.drawString(font,count,xx+9,countY,accent,false);
                    if(ww>90)line(g,"Pokémon",xx+12+font.width(count),countY,ww-font.width(count)-20,MUTED);
                }
            };
            addRenderableWidget(button);
        }
    }
    private void renderSmart(GuiGraphics g,int mx,int my,float delta){
        sectionHeader(g,"BOÎTES INTELLIGENTES","Objectif : "+(smartGoal==null?"aucun":smartGoalName));
        sectionFooter(g,notice.isEmpty()?"Catégories virtuelles • aucun déplacement réel":notice);
        super.render(g,mx,my,delta);
    }''')
replace_method('    private void renderTeam(', '    private boolean smartOpen', '''    private void renderTeam(GuiGraphics g,int mx,int my,float delta){
        sectionHeader(g,"ÉQUIPE","Équipe : "+team.size()+" / 6  |  Case choisie : "+(teamSlot+1));
        int cell=Math.max(35,(width-24)/3);
        for(int i=0;i<6;i++){
            final int index=i;var t=team.stream().filter(v->v.slot()==index).findFirst().orElse(null);
            int x=12+(i%3)*cell,y=96+(i/3)*40;
            panel(g,x,y,cell-3,18,i==teamSlot?ACCENT:t!=null&&t.shiny()?GOLD:EDGE);
            line(g,teamName(t)+(t==null?"":" Nv."+t.level()+" • "+t.perfect()+"/6 IV"),x+5,y+5,cell-12,t==null?MUTED:t.perfect()==6?GREEN:TEXT);
        }
        var selected=transferSelection();line(g,"PC : "+(selected.size()==1?name(selected.getFirst()):selected.size()+" sélectionnés (1 requis)"),12,151,width-24,ACCENT);
        if(height>225){
            panel(g,12,187,width-24,27,EDGE);
            line(g,"Transferts expérimentaux : activation serveur requise.",19,196,width-38,GOLD);
        }
        sectionFooter(g,notice.isEmpty()?"Choisis une case de l’équipe, puis une action.":notice);super.render(g,mx,my,delta);
    }''')
replace_method('    private void renderProfiles(', '    private boolean teamOpen', '''    private void renderProfiles(GuiGraphics g,int mx,int my,float delta){
        sectionHeader(g,"PROFILS","");
        panel(g,8,79,width-16,68,EDGE);panel(g,8,151,width-16,68,EDGE);
        line(g,"FILTRES  •  "+profiles.filters().size()+" / 32  •  "+selectedProfile,14,84,width-28,ACCENT);
        line(g,"OBJECTIFS  •  "+profiles.goals().size()+" / 32  •  "+selectedGoal,14,156,width-28,ACCENT);
        if(height>245)line(g,"Suivi : "+(watchedGoal==null?"aucun":activeGoal+" • "+newMatches+" nouveaux"),12,228,width-24,watchedGoal==null?MUTED:GREEN);
        sectionFooter(g,notice.isEmpty()?"Profils personnels • filtres et objectifs enregistrés":notice);
        super.render(g,mx,my,delta);
    }''')
swap('g.fill(0,0,width,height,0xff101923);g.fill(0,0,width,26,0xff182c39);g.drawString(font,"N E X U S  /  GÉNÉTIQUE",12,9,0xff79e4df,false);','sectionHeader(g,"GÉNÉTIQUE","");')
swap('g.drawString(font,font.plainSubstrByWidth(an,width-24),12,54,0xffc7dce2,false);g.drawString(font,font.plainSubstrByWidth(bn,width-24),12,65,0xffc7dce2,false);','''panel(g,8,50,width-16,25,EDGE);
        line(g,an,12,54,width-24,ACCENT);line(g,bn,12,65,width-24,TEXT);''')
swap('int x=12+i*sw;g.drawString(font,LABELS[i],x,137,0xff9caeb8,false);g.drawString(font,a.ivs().get(i)+" / "+b.ivs().get(i),x,148,(c.bothMask()&(1<<i))!=0?0xff75e4a0:(c.coverageMask()&(1<<i))!=0?0xffe6be65:0xffc7dce2,false);','''int x=12+i*sw;int color=(c.bothMask()&(1<<i))!=0?GREEN:(c.coverageMask()&(1<<i))!=0?GOLD:MUTED;
                panel(g,x,135,sw-3,23,color);line(g,LABELS[i],x+4,138,sw-10,MUTED);
                line(g,a.ivs().get(i)+" / "+b.ivs().get(i),x+4,148,sw-10,color);''')
swap('g.fill(12,y,width-12,y+15,c.pokemon().id().equals(geneticB)?0xff345a62:0xff203340);','panel(g,12,y,width-24,15,c.pokemon().id().equals(geneticB)?ACCENT:EDGE);')
swap('g.drawString(font,font.plainSubstrByWidth("Estimation groupes d\'œufs ; aucun IV garanti. Lecture seule.",width-24),12,height-12,0xff9caeb8,false);super.render(g,mx,my,delta);','sectionFooter(g,"Compatibilité estimée • aucun IV garanti • lecture seule");super.render(g,mx,my,delta);')
swap('g.fill(0,0,width,height,0xff101923);g.fill(0,0,width,26,0xff182c39);g.drawString(font,"N E X U S  /  ORGANISATION",12,9,0xff79e4df,false);','sectionHeader(g,"ORGANISATION","");panel(g,8,50,width-16,112,EDGE);')
# Avoid calling pose or render item functions on a null row; the detail path already checks this.
# DEV17: compact navigation, purpose-built pictograms and scroll feedback.
swap('String text=font.plainSubstrByWidth(label,Math.max(1,w-8));\n            g.drawString(font,text,x+(w-font.width(text))/2,y+(h-8)/2,!active?0xff70818b:danger?0xffffb3ac:chosen?0xff9bf5e8:0xffe4eff0,false);','''boolean nav=gridX>12&&x==14&&w==108&&y>=52&&y<=228&&!smartOpen&&!teamOpen&&!detailsOpen&&!profilesOpen&&!genetics&&!organizing;
            int color=!active?0xff70818b:danger?0xffffb3ac:chosen?0xff9bf5e8:0xffe4eff0;
            String text=font.plainSubstrByWidth(label,Math.max(1,w-(nav?25:8)));
            if(nav)drawNavIcon(g,navKind(label),x+6,y+5,chosen||hot?ACCENT:0xff94aeb8);
            g.drawString(font,text,nav?x+21:x+(w-font.width(text))/2,y+(h-8)/2,color,false);''')
swap('btn("Boîtes intelligentes",14,74,108,this::openSmart);','btn("Boîtes auto",14,74,108,this::openSmart);')
swap('private int toolbarY(int y){return y+(gridX==12?24:0);}', 'private int toolbarY(int y){return y-Math.max(0,(y-30)/24)*2+(gridX==12?24:0);}')
swap('top=(advanced?224:128)+(gridX==12?24:0);','top=(advanced?210:122)+(gridX==12?24:0);')
swap('    private static final int PANEL=', '''    private int navKind(String label){
        if(label.equals("Stockage"))return 0;
        if(label.startsWith("Boîtes"))return 1;
        if(label.equals("Dossiers"))return 2;
        if(label.equals("Génétique"))return 3;
        if(label.equals("Profils"))return 4;
        if(label.startsWith("Vue"))return 5;
        if(label.startsWith("Fiche"))return 6;
        if(label.equals("Équipe"))return 7;
        return 8;
    }
    private int categoryIcon(SmartViews.Category c){return switch(c){case ALL->0;case SHINY->9;case PERFECT->10;case BREEDERS->3;case FAVORITES->9;case GOAL,NEAR_GOAL->11;};}
    private void drawNavIcon(GuiGraphics g,int kind,int x,int y,int c){
        // Native pixel pictograms, no external textures.
        String[] pattern=switch(kind){
            case 0->new String[]{"1111111111","1000000001","1011111101","1000000001","1111111111","1000000001","1011111101","1000000001","1111111111","0000000000"};
            case 1->new String[]{"1100110011","1100110011","0000000000","1100110011","1100110011","0000000000","1100110011","1100110011","0000000000","0000000000"};
            case 2->new String[]{"1111000000","1001111111","1000000001","1111111111","1000000001","1000000001","1000000001","1000000001","1111111111","0000000000"};
            case 3->new String[]{"1000000001","0100000010","0011111100","0001001000","0000110000","0000110000","0001001000","0011111100","0100000010","1000000001"};
            case 4->new String[]{"0111111110","0100000010","0101111010","0100000010","0101111010","0100000010","0101111010","0100000010","0111111110","0000000000"};
            case 5->new String[]{"1101111111","1100000000","0000000000","1101111111","1100000000","0000000000","1101111111","1100000000","0000000000","0000000000"};
            case 6->new String[]{"1111111111","1000000001","1011001101","1011001101","1000000001","1011111101","1000000001","1111111111","0000000000","0000000000"};
            case 7->new String[]{"0110110110","1111111111","0110110110","0000000000","0110110110","1111111111","0110110110","0000000000","0000000000","0000000000"};
            case 8->new String[]{"0001100000","0001100000","1111111111","0001100000","0000000000","0000001100","1111111111","0000001100","0000001100","0000000000"};
            case 9->new String[]{"0000100000","0000100000","0001110000","0011111000","1111111110","0011111000","0001110000","0000100000","0000100000","0000000000"};
            case 10->new String[]{"0011111100","0110000110","1100000011","1101111011","0110000110","0010000100","0001001000","0000110000","0000000000","0000000000"};
            default->new String[]{"0011111100","0100000010","1011111101","1010000101","1010110101","1010110101","1010000101","1011111101","0100000010","0011111100"};
        };
        for(int yy=0;yy<pattern.length;yy++)for(int xx=0;xx<pattern[yy].length();xx++)if(pattern[yy].charAt(xx)=='1')g.fill(x+xx,y+yy,x+xx+1,y+yy+1,c);
    }
    private static final int PANEL=''')
swap('        if(height>top+46)g.disableScissor();','''        if(height>top+46)g.disableScissor();
        int totalRows=(Math.max(0,count())+Math.max(1,columns)-1)/Math.max(1,columns);
        int track=height-top-46;
        if(totalRows>visibleRows&&track>0&&visibleRows>0){
            int thumb=Math.min(track,Math.max(9,track*visibleRows/totalRows));
            int offset=(track-thumb)*scroll/Math.max(1,totalRows-visibleRows);
            g.fill(width-8,top,width-5,top+track,0xff293d49);
            g.fill(width-8,top+offset,width-5,top+offset+thumb,ACCENT);
        }''')
swap('String status=loading?"Chargement…":data.size()+" / "+capacity;', 'String status=loading?"Chargement…":data.size()+" / "+capacity;')
swap('g.drawString(font,status,width-12-font.width(status),9,0xffc7dce2,false);','''g.drawString(font,status,width-12-font.width(status),9,0xffc7dce2,false);
        int meterX=width-12-font.width(status)-68;
        if(meterX>125&&!loading)meter(g,meterX,11,60,4,data.size(),capacity,ACCENT);
        if(meterX>230)line(g,"STOCKAGE  /  "+(compact?"ÉLEVAGE":"GRILLE"),105,9,meterX-112,MUTED);''')

p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    p=root/f
    p.write_text(p.read_text().replace('0.1.0-dev15','0.1.0-dev17'))
print('NEXUS DEV17 interface refinement applied')
