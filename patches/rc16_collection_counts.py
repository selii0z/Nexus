from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# Count the entire snapshot, not just the current filters. Names are still stored
# per player and per physical region size by Organization.
swap('private int jumpMode=0,jumpBase=0;', '''private int jumpMode=0,jumpBase=0;
    private List<String> jumpFolders=List.of();
    private fr.nexus.core.CollectionCounts jumpCounts;
    private boolean folderJump(){return jumpMode==3;}
    private String jumpFolder(int n){return n==0?"":jumpFolders.get(n-1);}
    private String folderDisplay(int n){return n==0?"Sans dossier":jumpFolder(n);}
    private void refreshJumpCounts(){
        jumpCounts=fr.nexus.core.CollectionCounts.of(data,capacity,regionSize());
    }''')
swap('private int jumpMin(){return jumpMode==1?0:1;}','private int jumpMin(){return jumpMode==1||folderJump()?0:1;}')
swap('private int jumpMax(){return jumpMode==0?pages():regions();}','private int jumpMax(){return folderJump()?jumpFolders.size():jumpMode==0?pages():regions();}')
swap('private int jumpCurrent(){return jumpMode==0?page+1:jumpMode==1?region:destination;}','''private int jumpCurrent(){
        return folderJump()?Math.max(0,jumpFolders.indexOf(chosenFolder)+1):
            jumpMode==0?page+1:jumpMode==1?region:destination;
    }''')
swap('jumpMode=mode;jumpOpen=true;jumpNotice="";jumpValue=""+jumpCurrent();','''jumpMode=mode;jumpOpen=true;jumpNotice="";
        if(folderJump())jumpFolders=folders.stream().sorted(String.CASE_INSENSITIVE_ORDER).toList();
        jumpValue=""+jumpCurrent();''')
swap('''        jumpOpen=false;
        if(jumpMode==0)navigatePage(n-1);''','''        if(folderJump()){
            String target=jumpFolder(n);
            if(!target.isEmpty()&&!folders.contains(target)){
                jumpNotice="Ce dossier n’existe plus. Rouvre la liste.";return;
            }
            chosenFolder=target;jumpOpen=false;rebuildWidgets();return;
        }
        jumpOpen=false;
        if(jumpMode==0)navigatePage(n-1);''')
swap('''    private void initJump(){
        btn("Retour",12,29,75,this::closeJump);''','''    private void initJump(){
        refreshJumpCounts();
        btn("Retour",12,29,75,this::closeJump);''')
swap('''            String name=jumpMode==0?"Page "+n:n==0?"Toutes":n+" · "+zoneName(n);
            int x=12+(i%cols)*(bw+4),y=78+(i/cols)*24;
            btn((n==jumpCurrent()?"✓ ":"")+name,x,y,bw,()->chooseJump(n));''','''            String name,tip;
            if(folderJump()){
                int used=jumpCounts.folderCount(jumpFolder(n));
                name="["+used+"] "+folderDisplay(n);
                tip=folderDisplay(n)+" • "+used+" Pokémon • numéro "+n;
            }else if(jumpMode==0){
                name="Page "+n;tip="Page "+n+" des résultats filtrés";
            }else if(n==0){
                name="Toutes ("+data.size()+")";tip="Toutes les zones de stockage";
            }else{
                int free=jumpCounts.free(n),used=jumpCounts.used(n),total=jumpCounts.capacity(n);
                name=(jumpMode==2?free+" libres":used+"/"+total)+" · "+zoneName(n);
                tip="Zone "+n+" : "+zoneName(n)+" • "+used+" occupées / "+total+" • "+free+" libres";
            }
            int x=12+(i%cols)*(bw+4),y=78+(i/cols)*24;
            Button tile=btn((n==jumpCurrent()?"✓ ":"")+name,x,y,bw,()->chooseJump(n));
            tile.setTooltip(net.minecraft.client.gui.components.Tooltip.create(Component.literal(tip)));''')
swap('String title=jumpMode==0?"PAGES DE RÉSULTATS":jumpMode==1?"ZONES DE STOCKAGE":"ZONE DE DESTINATION";','String title=folderJump()?"CHOISIR UN DOSSIER":jumpMode==0?"PAGES DE RÉSULTATS":jumpMode==1?"ZONES DE STOCKAGE":"ZONE DE DESTINATION";')
swap('''        line(g,jumpMode==0?"Pages du filtre actuel : "+jumpMax():
            "Zones de "+regionSize()+" places • "+jumpMax()+" zones",12,54,width-24,ACCENT);
        line(g,jumpMode==0?"Navigation uniquement":jumpMode==1?"0 = toutes les zones":"Choisir ne déplace aucun Pokémon",12,65,width-24,MUTED);''','''        line(g,folderJump()?jumpFolders.size()+" dossiers • effectifs du PC entier":
            jumpMode==0?"Pages du filtre actuel : "+jumpMax():
            "Zones de "+regionSize()+" places • "+jumpMax()+" zones",12,54,width-24,ACCENT);
        line(g,folderJump()?"0 = sans dossier • choix uniquement":
            jumpMode==0?"Navigation uniquement":jumpMode==1?"Occupées / capacité • noms propres à cette taille":"Places libres • aucun déplacement automatique",12,65,width-24,MUTED);''')
swap('btn("Dossier suivant",16+2*w,29,w,this::cycleFolder);','btn("Choisir dossier",16+2*w,29,w,()->openJump(3));')
swap('edit.setHint(Component.literal("Nouveau nom (32 caractères)"));','edit.setHint(Component.literal("Nom (32 caractères) • vide = réinitialiser une zone"));')
swap('''g.drawString(font,font.plainSubstrByWidth("Zone "+destination+" / "+regions()+" ("+regionSize()+" places) : "+zoneName(destination),width-24),12,168,0xff79e4df,false);''','''var counts=organizationCounts();
        line(g,zoneName(destination)+" • "+counts.used(destination)+"/"+counts.capacity(destination)+" occupées • "+counts.free(destination)+" libres",12,168,width-24,ACCENT);''')
# Cache the organization summary by the immutable snapshot reference and region size.
swap('    private void renderOrganization(GuiGraphics g,int mx,int my,float delta){','''    private List<PokemonRow> orgCountSource;
    private int orgCountSize=-1,orgCountCapacity=-1;
    private fr.nexus.core.CollectionCounts orgCounts;
    private fr.nexus.core.CollectionCounts organizationCounts(){
        if(orgCounts==null||orgCountSource!=data||orgCountSize!=regionSize()||orgCountCapacity!=capacity){
            orgCounts=fr.nexus.core.CollectionCounts.of(data,capacity,regionSize());
            orgCountSource=data;orgCountSize=regionSize();orgCountCapacity=capacity;
        }
        return orgCounts;
    }
    private void renderOrganization(GuiGraphics g,int mx,int my,float delta){''')
# Invalidate on any apply, even if a future snapshot implementation mutates the list in place.
swap('private void apply(boolean reset){rangeAnchor=null;inspectedCache=null;appearanceKeys.clear();region=', 'private void apply(boolean reset){orgCounts=null;rangeAnchor=null;inspectedCache=null;appearanceKeys.clear();region=')
p.write_text(s)
q=root/'src/main/java/fr/nexus/core/CollectionCounts.java'
q.write_text('''package fr.nexus.core;
import java.util.*;
/** Read-only occupancy of the real PC snapshot and virtual folder membership. */
public final class CollectionCounts {
    private final int total,size;
    private final int[] occupied;
    private final Map<String,Integer> folders;
    private CollectionCounts(int total,int size,int[] occupied,Map<String,Integer> folders){
        this.total=total;this.size=size;this.occupied=occupied;this.folders=Map.copyOf(folders);
    }
    public static CollectionCounts of(List<PokemonRow> rows,int capacity,int size){
        if(capacity<0||size<=0)throw new IllegalArgumentException("Invalid capacity");
        int[] occupied=new int[StorageView.pages(capacity,size)];
        var folders=new HashMap<String,Integer>();
        var seenSlots=new HashSet<Long>();
        for(var p:rows){
            long position=(long)p.box()*30+p.slot();
            if(p.box()<0||p.slot()<0||p.slot()>=30||position>=capacity||!seenSlots.add(position))continue;
            occupied[(int)(position/size)]++;
            folders.merge(p.folder(),1,Integer::sum);
        }
        return new CollectionCounts(capacity,size,occupied,folders);
    }
    public int capacity(int region){
        if(region<1||region>occupied.length)return 0;
        return (int)Math.max(0,Math.min((long)size,total-(long)(region-1)*size));
    }
    public int used(int region){return region<1||region>occupied.length?0:occupied[region-1];}
    public int free(int region){return capacity(region)-used(region);}
    public int folderCount(String folder){return folders.getOrDefault(folder,0);}
}
''')
q=root/'tests/CollectionCountsTest.java'
q.write_text('''import fr.nexus.core.*;
import java.util.*;
public class CollectionCountsTest{
    static PokemonRow row(int box,int slot,String folder){
        return new PokemonRow(UUID.randomUUID(),box,slot,"","Gobou",1,"MALE",false,List.of(31,31,31,31,31,31),"","",List.of(),false,"",List.of(),folder);
    }
    public static void main(String[] args){
        var rows=List.of(row(0,0,"Élevage"),row(1,29,""),row(2,0,"Élevage"),row(4,29,"Shiny"),row(4,29,"Shiny"),row(5,0,""),row(-1,0,""),row(0,30,""));
        var c=CollectionCounts.of(rows,150,60);
        assert c.used(1)==2&&c.free(1)==58;
        assert c.used(2)==1&&c.free(2)==59;
        assert c.capacity(3)==30&&c.used(3)==1&&c.free(3)==29;
        assert c.capacity(4)==0&&c.free(0)==0;
        assert c.folderCount("Élevage")==2&&c.folderCount("")==1&&c.folderCount("Shiny")==1&&c.folderCount("Unknown")==0;
        var empty=CollectionCounts.of(List.of(),0,120);
        assert empty.free(1)==0;
        System.out.println("RC16 : occupation réelle, dernière zone partielle, doublons, dossiers : OK");
    }
}
''')
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc15','0.1.0-rc16'))
print('NEXUS RC16 direct folder chooser and physical zone occupancy applied')
