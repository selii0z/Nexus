from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1,f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# Default to a straightforward folder browser. Retain the former screen for
# rename/delete, physical zone labels and other advanced organization tasks.
swap('    private void initOrganization(){','''    private boolean folderAdvanced=false;
    private int folderPage=0;
    private int folderRows(){return Math.max(1,(height-132)/26);}
    private int folderPages(){return Math.max(1,(folders.size()+folderRows()-1)/folderRows());}
    private void openFolderDirect(String folder){
        // Opening a folder is a fresh view, not an intersection with an
        // old species search. Hidden selection must not follow the user.
        selection.clear();rangeAnchor=null;
        query=nature=ability=group="";minimum=mask=region=0;
        onlyFavorites=goalFilter=false;smartCategory=SmartViews.Category.ALL;
        sex=StorageView.Sex.ALL;shiny=StorageView.Shiny.ALL;
        sort=StorageView.Sort.IV;folderFilter=folder;chosenFolder=folder;
        organizing=false;folderAdvanced=false;advanced=false;
        apply(true);rebuildWidgets();
    }
    private void assignFolderDirect(String folder){
        if(!folders.contains(folder)){notice="Ce dossier n’existe plus.";return;}
        int count=selection.inScope(shown).size();
        if(count==0||count>480){
            notice=count==0?"Sélectionne d’abord des Pokémon dans le stockage.":"480 Pokémon maximum par classement.";
            return;
        }
        // Existing server path validates UUID, position, ownership and
        // target folder. Virtual classification replaces the old label.
        chosenFolder=folder;
        organizeRequest(3,folder,"");
    }
    private void initSimpleFolders(){
        int navW=Math.max(1,(width-28)/2);
        btn("Retour stockage",12,29,navW,()->{organizing=false;folderAdvanced=false;rebuildWidgets();});
        btn("Gestion avancée",16+navW,29,navW,()->{folderAdvanced=true;rebuildWidgets();});
        int createW=Math.min(116,Math.max(60,width/3));
        var edit=smoothField(12,55,Math.max(1,width-28-createW),20,Component.literal("Nouveau dossier"));
        edit.setMaxLength(32);edit.setValue(organizationName);
        edit.setHint(Component.literal("Nom du dossier : Pokémon PvP..."));
        edit.setResponder(v->organizationName=v);addRenderableWidget(edit);
        btn("Créer dossier",width-12-createW,55,createW,()->{
            if(organizationName.isBlank()){notice="Entre un nom de dossier.";return;}
            organizeRequest(0,"",organizationName);
        });
        folderPage=Math.max(0,Math.min(folderPage,folderPages()-1));
        btn("<",12,height-42,28,()->{folderPage=Math.max(0,folderPage-1);});
        btn(">",width-40,height-42,28,()->{folderPage=Math.min(folderPages()-1,folderPage+1);});
    }
    private void renderSimpleFolders(GuiGraphics g,int mx,int my,float delta){
        sectionHeader(g,"MES DOSSIERS","");
        int count=selection.inScope(shown).size();
        line(g,count+" Pokémon sélectionnés • classement virtuel",12,82,width-24,ACCENT);
        int actionW=Math.min(130,Math.max(60,(width-30)/4));
        int addX=width-12-actionW,openX=addX-5-actionW;
        var counts=organizationCounts();
        for(int i=0;i<folderRows();i++){
            int index=folderPage*folderRows()+i,y=96+i*26;
            if(index>=folders.size()||y+22>height-42)break;
            String folder=folders.get(index);
            softTile(g,12,y,width-24,22,0xff233238);
            drawNavIcon(g,2,18,y+6,GOLD);
            line(g,folder+" ("+counts.folderCount(folder)+")",34,y+6,Math.max(1,openX-40),TEXT);
            boolean hotOpen=mx>=openX&&mx<openX+actionW&&my>=y&&my<y+22;
            boolean hotAdd=mx>=addX&&mx<addX+actionW&&my>=y&&my<y+22;
            softTile(g,openX,y,actionW,22,hotOpen?0xff30484f:0xff203138);
            softTile(g,addX,y,actionW,22,count==0?0xff203138:hotAdd?0xff31595e:0xff2e555b);
            g.drawCenteredString(font,"Ouvrir",openX+actionW/2,y+7,TEXT);
            g.drawCenteredString(font,ellipsize("Ranger ("+count+")",actionW-8),addX+actionW/2,y+7,count==0?MUTED:ACCENT);
        }
        if(folders.isEmpty())line(g,"Crée ton premier dossier, par exemple Pokémon PvP.",12,102,width-24,MUTED);
        g.drawCenteredString(font,"Page "+(folderPage+1)+" / "+folderPages(),width/2,height-36,MUTED);
        sectionFooter(g,notice.isEmpty()?"Ranger remplace le dossier précédent, sans déplacer ni relâcher le Pokémon.":notice);
        super.render(g,mx,my,delta);
    }
    private void initOrganization(){
        if(!folderAdvanced){initSimpleFolders();return;}
        btn("Vue simple",12,height-42,90,()->{folderAdvanced=false;rebuildWidgets();});''')
swap('    private void renderOrganization(GuiGraphics g,int mx,int my,float delta){','''    private void renderOrganization(GuiGraphics g,int mx,int my,float delta){
        if(!folderAdvanced){renderSimpleFolders(g,mx,my,delta);return;}''')
# Route row clicks before the generic storage click handler. No action
# happens when clicking the folder name or the gap between the buttons.
swap('    @Override public boolean mouseClicked(double x,double y,int button){','''    @Override public boolean mouseClicked(double x,double y,int button){
        if(organizing&&!folderAdvanced&&!jumpOpen&&!smartOpen){
            if(button==0&&y>=96&&y<height-42){
                int row=(int)(y-96)/26,index=folderPage*folderRows()+row;
                if(row<folderRows()&&((int)(y-96)%26)<22&&index<folders.size()){
                    int actionW=Math.min(130,Math.max(60,(width-30)/4));
                    int addX=width-12-actionW,openX=addX-5-actionW;
                    String folder=folders.get(index);
                    if(x>=addX&&x<addX+actionW){assignFolderDirect(folder);return true;}
                    if(x>=openX&&x<openX+actionW){openFolderDirect(folder);return true;}
                }
            }
            return super.mouseClicked(x,y,button);
        }''')
# Keep the old physical-zone and profile functions available without
# exposing their controls in the routine workflow. Do not modify packets.
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc33','0.1.0-rc34'))
print('NEXUS RC34: direct folder browser, explicit virtual assignment and advanced management retained')
