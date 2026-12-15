from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

swap('    private UUID inspectedId,rangeAnchor;', '''    private UUID inspectedId,rangeAnchor;
    // 0: filtered page, 1: physical storage zone filter, 2: movement destination.
    private boolean jumpOpen=false;
    private int jumpMode=0,jumpBase=0;
    private String jumpValue="",jumpNotice="";
    private Button pageJumpButton;
    private int jumpMin(){return jumpMode==1?0:1;}
    private int jumpMax(){return jumpMode==0?pages():regions();}
    private int jumpCurrent(){return jumpMode==0?page+1:jumpMode==1?region:destination;}
    private int jumpColumns(){return width>=500?4:3;}
    private int jumpRows(){return Math.max(0,Math.min(4,(height-122)/24));}
    private int jumpTiles(){return Math.max(1,jumpColumns()*jumpRows());}
    private void openJump(int mode){
        jumpMode=mode;jumpOpen=true;jumpNotice="";jumpValue=""+jumpCurrent();
        jumpBase=jumpMin()+Math.max(0,(jumpCurrent()-jumpMin())/jumpTiles())*jumpTiles();
        rebuildWidgets();
    }
    private void closeJump(){jumpOpen=false;rebuildWidgets();}
    private void chooseJump(int n){
        if(n<jumpMin()||n>jumpMax()){jumpNotice="Choisis un numéro entre "+jumpMin()+" et "+jumpMax()+".";return;}
        jumpOpen=false;
        if(jumpMode==0)navigatePage(n-1);
        else if(jumpMode==1){region=n;apply(true);}
        else destination=n;
        rebuildWidgets();
    }
    private void submitJump(){
        try{chooseJump(Integer.parseInt(jumpValue.trim()));}
        catch(NumberFormatException e){jumpNotice="Entre un numéro valide.";}
    }
    private void jumpBlock(int direction){
        int maxBase=jumpMin()+Math.max(0,(jumpMax()-jumpMin())/jumpTiles())*jumpTiles();
        jumpBase=Math.max(jumpMin(),Math.min(maxBase,jumpBase+direction*jumpTiles()));
        rebuildWidgets();
    }
    private void initJump(){
        btn("Retour",12,29,75,this::closeJump);
        int inputW=Math.max(40,width-200);
        var edit=new EditBox(font,93,29,inputW,20,Component.literal("Numéro"));
        edit.setMaxLength(7);edit.setValue(jumpValue);edit.setFilter(v->v.isEmpty()||v.matches("[0-9]+"));
        edit.setResponder(v->{jumpValue=v;jumpNotice="";});addRenderableWidget(edit);
        btn("Aller",width-101,29,89,this::submitJump);
        int cols=jumpColumns(),bw=Math.max(1,(width-24-(cols-1)*4)/cols);
        jumpBase=Math.min(jumpBase,jumpMin()+Math.max(0,(jumpMax()-jumpMin())/jumpTiles())*jumpTiles());
        for(int i=0;i<jumpColumns()*jumpRows();i++){
            final int n=jumpBase+i;if(n>jumpMax())break;
            String name=jumpMode==0?"Page "+n:n==0?"Toutes":n+" · "+zoneName(n);
            int x=12+(i%cols)*(bw+4),y=78+(i/cols)*24;
            btn((n==jumpCurrent()?"✓ ":"")+name,x,y,bw,()->chooseJump(n));
        }
        if(jumpRows()>0){
            int bw2=Math.max(1,(width-28)/2);
            btn("< Précédents",12,height-42,bw2,()->jumpBlock(-1));
            btn("Suivants >",16+bw2,height-42,bw2,()->jumpBlock(1));
        }
    }
    private void renderJump(GuiGraphics g,int mx,int my,float delta){
        String title=jumpMode==0?"PAGES DE RÉSULTATS":jumpMode==1?"ZONES DE STOCKAGE":"ZONE DE DESTINATION";
        sectionHeader(g,title,"");
        line(g,jumpMode==0?"Pages du filtre actuel : "+jumpMax():
            "Zones de "+regionSize()+" places • "+jumpMax()+" zones",12,54,width-24,ACCENT);
        line(g,jumpMode==0?"Navigation uniquement":jumpMode==1?"0 = toutes les zones":"Choisir ne déplace aucun Pokémon",12,65,width-24,MUTED);
        sectionFooter(g,jumpNotice.isEmpty()?"Entrée : valider • aucune modification du stockage":jumpNotice);
        super.render(g,mx,my,delta);
    }''')
swap('return !loading&&!quickFiltersOpen&&!viewsOpen','return !loading&&!jumpOpen&&!quickFiltersOpen&&!viewsOpen')
swap('''        // Never intercept typing, text selection or navigation within a text field.''','''        if(jumpOpen&&(key==org.lwjgl.glfw.GLFW.GLFW_KEY_ENTER||key==org.lwjgl.glfw.GLFW.GLFW_KEY_KP_ENTER)){
            submitJump();return true;
        }
        if(jumpOpen&&key==org.lwjgl.glfw.GLFW.GLFW_KEY_ESCAPE){closeJump();return true;}
        // Never intercept typing, text selection or navigation within a text field.''')
swap('loadDisplayPrefs();zoneButton=null;scrollingBar=false;','loadDisplayPrefs();zoneButton=null;pageJumpButton=null;scrollingBar=false;\n        if(jumpOpen){initJump();return;}')
swap('        if(quickFiltersOpen){renderQuickFilters(g,mx,my,delta);return;}','        if(jumpOpen){renderJump(g,mx,my,delta);return;}\n        if(quickFiltersOpen){renderQuickFilters(g,mx,my,delta);return;}')
swap('if(quickFiltersOpen||viewsOpen||smartOpen||teamOpen||detailsOpen)return super.mouseClicked','if(jumpOpen||quickFiltersOpen||viewsOpen||smartOpen||teamOpen||detailsOpen)return super.mouseClicked')
swap('if(quickFiltersOpen||viewsOpen||smartOpen||teamOpen)return super.mouseScrolled','if(jumpOpen||quickFiltersOpen||viewsOpen||smartOpen||teamOpen)return super.mouseScrolled')
swap('&&!viewsOpen&&!quickFiltersOpen&&height>top+46','&&!viewsOpen&&!quickFiltersOpen&&!jumpOpen&&height>top+46')
swap('()->{region=(region+1)%(regions()+1);apply(true);rebuildWidgets();});','()->openJump(1));')
swap('()->{destination=destination%regions()+1;rebuildWidgets();});','()->openJump(2));')
swap('btn("Zone cible +",12,143,w,()->destination=destination%regions()+1);','btn("Choisir zone cible",12,143,w,()->openJump(2));')
swap('btn("<",12,height-24,28,()->navigatePage(page-1));btn(">",width-40,height-24,28,()->navigatePage(page+1));','''btn("<",12,height-24,28,()->navigatePage(page-1));btn(">",width-40,height-24,28,()->navigatePage(page+1));
        int pw=Math.min(168,Math.max(50,width-90));
        pageJumpButton=btn("Page "+(page+1)+" / "+pages(),(width-pw)/2,height-24,pw,()->openJump(0));''')
swap('g.drawCenteredString(font,font.plainSubstrByWidth((goalFilter?"Objectif • ":smartCategory==SmartViews.Category.ALL?"":smartLabel(smartCategory)+" • ")+shown.size()+" résultats • "+(page+1)+" / "+pages()+(folderFilter==null?"":" • "+(folderFilter.isEmpty()?"Sans dossier":folderFilter)),Math.max(1,width-86)),width/2,height-18,0xffb4c9d1);','''if(pageJumpButton!=null)pageJumpButton.setMessage(Component.literal("Page "+(page+1)+" / "+pages()+"  ▾"));
        if(width>=420){
            int side=(width-180)/2-48;
            line(g,shown.size()+" résultats",46,height-17,Math.max(1,side),MUTED);
            String scope=folderFilter!=null?(folderFilter.isEmpty()?"Sans dossier":folderFilter):goalFilter?"Objectif":smartCategory!=SmartViews.Category.ALL?smartLabel(smartCategory):zoneName(region);
            line(g,scope,width/2+90,height-17,Math.max(1,side),ACCENT);
        }''')
# Keep the page-scoped shortcut distinct from all-filter bulk operations.
# All original server safeguards and confirmation screens remain unchanged.
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc11','0.1.0-rc12'))
print('NEXUS RC12 direct page and storage zone navigation applied')
