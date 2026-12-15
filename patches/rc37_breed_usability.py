from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/core/BreedingOdds.java'
s=p.read_text()
a='    public static double nature('
assert s.count(a)==1
s=s.replace(a,'''    /** Probability of at least one success in independent eggs with unchanged parents/items. */
    public static double atLeastOne(double chance,int eggs){
        if(!Double.isFinite(chance)||chance<0||chance>1||eggs<0)return -1;
        if(eggs==0||chance==0)return 0;
        if(chance==1)return 1;
        return -Math.expm1(eggs*Math.log1p(-chance));
    }
    public static double nature(''')
p.write_text(s)
p=root/'tests/BreedingOddsTest.java'
s=p.read_text().replace('        System.out.println("BreedingOddsTest passed");','''        near(BreedingOdds.atLeastOne(.5,2),.75);
        near(BreedingOdds.atLeastOne(1.0/1024,38),1-Math.pow(1023.0/1024,38));
        near(BreedingOdds.atLeastOne(0,100),0);
        near(BreedingOdds.atLeastOne(1,0),0);
        near(BreedingOdds.atLeastOne(1,100),1);
        assert BreedingOdds.atLeastOne(-1,38)==-1;
        System.out.println("BreedingOddsTest passed");''')
p.write_text(s)
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1,f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)
swap('private int simA=-1,simB=-1,breedTicks=0;',
     'private int simA=-1,simB=-1,breedTicks=0,breedWait=0,breedBatch=38;')
swap('private int breedBand(){return height>=340&&width>=440?106:0;}',
     'private int breedBand(){return height>=365&&width>=440?140:height>=340&&width>=440?106:0;}')
swap('''    private void cycleBreedItem(boolean a){
        if(a)simA=simA>=8?-1:simA+1;else simB=simB>=8?-1:simB+1;
        breedSent="";breedReply=null;breedTicks=0;''','''    private void breedPreset(int a,int b){
        simA=a;simB=b;invalidateBreedItems();
    }
    private void cycleBreedItem(boolean a){
        if(a)simA=simA>=8?-1:simA+1;else simB=simB>=8?-1:simB+1;
        invalidateBreedItems();
    }
    private void invalidateBreedItems(){
        breedSent="";breedReply=null;breedToken=null;breedTicks=0;breedWait=0;''')
swap('''        if(!genetics||parentPicker!=0||profilesOpen||breedBand()==0){breedSent="";breedTicks=0;breedReply=null;return;}''',
     '''        if(!genetics||parentPicker!=0||profilesOpen||breedBand()==0){breedSent="";breedTicks=0;breedWait=0;breedReply=null;breedToken=null;return;}''')
swap('''        if(a==null||b==null){breedSent="";breedReply=null;breedTicks=0;return;}
        String key=a.id()+":"+a.box()+":"+a.slot()+"|"+b.id()+":"+b.box()+":"+b.slot()+"|"+simA+":"+simB;''',
     '''        if(a==null||b==null){breedSent="";breedReply=null;breedTicks=0;breedWait=0;breedToken=null;return;}
        String key=breedKey(a,b);
        if(breedReply==null&&breedWait<Integer.MAX_VALUE)breedWait++;''')
swap('''            breedReply=null;
            // Throttle rapid clicks; always request the newest configuration.''',
     '''            breedReply=null;breedToken=null;
            // Throttle rapid clicks; always request the newest configuration.''')
swap('''    public static void receiveBreed(Nexus.BreedReply p){''','''    private String breedKey(PokemonRow a,PokemonRow b){
        return a.id()+":"+a.box()+":"+a.slot()+"|"+b.id()+":"+b.box()+":"+b.slot()+"|"+simA+":"+simB;
    }
    public static void receiveBreed(Nexus.BreedReply p){''')
swap('''            String key=a.id()+":"+a.box()+":"+a.slot()+"|"+b.id()+":"+b.box()+":"+b.slot()+"|"+s.simA+":"+s.simB;
            if(key.equals(s.breedSent))s.breedReply=p;''',
     '''            if(s.breedKey(a,b).equals(s.breedSent)){s.breedReply=p;s.breedWait=0;}''')
swap('''        var r=breedReply;
        if(r==null){line(g,geneticA==null||geneticB==null?"Choisis les deux parents.":"Calcul des chances avec le serveur…",18,y+40,w-12,MUTED);return;}''',
     '''        var a=geneticRow(geneticA);var b=geneticRow(geneticB);
        var r=a!=null&&b!=null&&breedKey(a,b).equals(breedSent)?breedReply:null;
        if(r==null){
            String msg=a==null||b==null?"Choisis les deux parents.":breedWait>120?"Pas de réponse du serveur • vérifie que NEXUS est à jour des deux côtés.":"Calcul des chances avec le serveur…";
            line(g,msg,18,y+40,w-12,MUTED);return;
        }''')
swap('''        line(g,r.note()+" • IV : valeurs exactes, pas cumulées.",lx,y+91,w-12,MUTED);''',
     '''        line(g,r.note()+" • IV : valeurs exactes, pas cumulées.",lx,y+91,w-12,MUTED);
        if(breedBand()>=140){
            int n=breedBatch;
            line(g,"Sur "+n+" œufs : au moins un 6 IV = "+pct(fr.nexus.core.BreedingOdds.atLeastOne(r.p6(),n)),lx,y+128,w-12,ACCENT);
        }''')
swap('''            simButtonB=btn("B : "+itemLabel(simB),22+bw,y,bw,()->cycleBreedItem(false));
        }''',
     '''            simButtonB=btn("B : "+itemLabel(simB),22+bw,y,bw,()->cycleBreedItem(false));
            if(breedBand()>=140){
                int ww=Math.max(1,(width-48)/3),yy=174+geneticsShift()+103;
                btn("Stase A / Nœud B",18,yy,ww,()->breedPreset(2,1));
                btn("Nœud A / Stase B",20+ww,yy,ww,()->breedPreset(1,2));
                btn("Lot : "+breedBatch+" œufs",22+2*ww,yy,ww,()->{
                    breedBatch=switch(breedBatch){case 38->100;case 100->300;default->38;};rebuildWidgets();
                });
            }
        }''')
# Keep low-height partner row geometry consistent with the new optional band.
# Do not multiply shiny chance over a batch: streak changes after each hatch.
p.write_text(s)
# Confirm the exact codepath for the same baby form contains a unique
# parent pair. If a form resolver returns ambiguous pairs, withhold talent.
p=root/'src/main/java/fr/nexus/BreedingSimulation.java'
s=p.read_text()
swap('''        var pair=(kotlin.Pair<?,?>)((List<?>)e.getValue()).getFirst();''',
     '''        var pairs=(List<?>)e.getValue();
        if(pairs.isEmpty())return Nexus.BreedReply.error(req.token(),"Aucun couple exploitable.");
        var pair=(kotlin.Pair<?,?>)pairs.getFirst();''')
swap('''        var t=talent(source,baby,flag(cfg,"getHiddenAbilitiesEnabled"),flag(cfg,"getForcedAbilitiesEnabled"));''',
     '''        var t=pairs.size()==1?talent(source,baby,flag(cfg,"getHiddenAbilitiesEnabled"),flag(cfg,"getForcedAbilitiesEnabled")):new Talent("",-1,-1);''')
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc36','0.1.0-rc37'))
print('NEXUS RC37 two breeding item presets, batch 6-IV probability, stale result protection and server timeout hint')
