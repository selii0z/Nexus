from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# Separate chromatic status from favorites; both can coexist.
swap('    private void drawCollectionCard(GuiGraphics g,PokemonRow p,int x,int y,boolean selected,boolean hover){','''    private static final ResourceLocation SHINY_BADGE=ResourceLocation.fromNamespaceAndPath("cobblemon","textures/gui/summary/icon_shiny.png");
    private void shinyBadge(GuiGraphics g,int x,int y,int size){
        textureRegion(g,SHINY_BADGE,x,y,size,size,0,0,16,16,16,16);
    }
    private void drawCollectionCard(GuiGraphics g,PokemonRow p,int x,int y,boolean selected,boolean hover){''')
swap('''        if(p.shiny())drawNavIcon(g,9,x+w-15,y+18,GOLD);
        else if(p.favorite())drawNavIcon(g,9,x+w-15,y+18,ACCENT);''','''        if(p.shiny())shinyBadge(g,x+w-15,y+17,11);
        if(p.favorite())drawNavIcon(g,9,x+w-15,y+29,ACCENT);''')
swap('g.fill(x+w-scoreW-4,y+38,x+w-4,y+49,0xff21343c);','''g.fill(x+w-scoreW-4,y+38,x+w-4,y+49,p.perfect()==6?0xff245344:0xff21343c);
        if(p.perfect()==6){
            g.fill(x+4,y+49,x+w-3,y+50,GREEN);
        }''')
swap('if(p.shiny())drawNavIcon(g,9,x+9,y+26,GOLD);','if(p.shiny())shinyBadge(g,x+8,y+24,12);')
swap('if(p.shiny())drawNavIcon(g,9,x+5,y+5,GOLD);','if(p.shiny())shinyBadge(g,x+5,y+5,11);')
# Enlarge native profile, put item and move PP in dedicated rows. All data
# comes from the existing read-only PokemonDetails payload.
a=s.index('    private void renderDetails(')
b=s.index('    private boolean profilesOpen',a)
s=s[:a]+'''    private static final String[] FULL_STATS={"PV","Attaque","Défense","Atq. Spé.","Déf. Spé.","Vitesse"};
    private static final int[] DETAIL_COLORS={0xff75e4a0,0xffed9691,0xffe5b16b,0xffc7a2eb,0xffe2d17d,0xff79dbe4};
    private int detailBottom(){return 392;}
    private void renderDetails(GuiGraphics g,int mx,int my,float delta){
        sectionHeader(g,detailIds.size()==2?"COMPARATEUR PVP":"FICHE POKÉMON","");
        int w=(width-24)/Math.max(1,details.size());
        if(height>74){
            g.enableScissor(0,53,width,height-20);g.pose().pushPose();g.pose().translate(0,-detailScroll,0);
            try{
                if(details.isEmpty()){
                    panel(g,12,56,width-24,42,EDGE);
                    line(g,detailMessage.isEmpty()?"Chargement des données…":detailMessage,20,69,width-40,GOLD);
                }
                for(int i=0;i<details.size();i++){
                    var d=details.get(i);var p=geneticRow(d.id());int x=12+i*w,cw=w-5;
                    if(cw<70)continue;
                    panel(g,x,54,cw,100,p!=null&&p.shiny()?GOLD:EDGE);
                    pcHeader(g,x+1,55,cw-2,16);
                    if(p==null){line(g,"Pokémon absent du PC",x+7,58,cw-14,GOLD);continue;}
                    genderIcon(g,p,x+cw-12,59);
                    line(g,name(p)+"  Nv. "+d.level(),x+7,59,cw-27,p.shiny()?GOLD:ACCENT);
                    int ps=cw>=190?66:cw>=125?42:25;
                    int tx=x+ps+14,tw=cw-ps-21;
                    textureRegion(g,PC_PORTRAIT,x+6,76,ps,ps,0,0,66,66,66,66);
                    if(models)portraitAt(g,p,x+8,78,(ps-4)/16f);
                    if(p.shiny())shinyBadge(g,x+7,77,12);
                    if(p.favorite())drawNavIcon(g,9,x+7,90,ACCENT);
                    if(protectedForRelease(p)&&ps>=42)drawLock(g,x+7,102,GOLD);
                    line(g,p.perfect()+"/6 IV • "+p.total()+"/186",tx,77,tw,p.perfect()==6?GREEN:ACCENT);
                    line(g,"Nature : "+localized("nature",d.nature()),tx,89,tw,TEXT);
                    line(g,"Talent : "+localized("ability",d.ability()),tx,101,tw,TEXT);
                    line(g,switch(d.talent()){case HIDDEN->"Talent caché";case NORMAL->"Talent normal";case UNKNOWN->"Type de talent indéterminé";},tx,113,tw,d.talent()==PokemonDetails.Talent.HIDDEN?GOLD:MUTED);
                    line(g,"PV "+d.health()+" / "+d.maxHealth(),tx,125,tw,TEXT);
                    meter(g,x+7,145,cw-14,4,d.health(),d.maxHealth(),GREEN);
                    panel(g,x,158,cw,132,EDGE);
                    pcHeader(g,x+1,159,cw-2,15);
                    line(g,"STATISTIQUES",x+7,163,cw-14,ACCENT);
                    int labelW=cw>=200?cw*3/10:cw/4;
                    int sw=Math.max(1,(cw-labelW-14)/3);
                    int sx=x+7+labelW;
                    line(g,"STAT",x+7,180,labelW-2,MUTED);
                    String[] headers={"IV","EV","RÉEL"};
                    for(int j=0;j<3;j++)line(g,headers[j],sx+j*sw,180,sw-2,MUTED);
                    for(int j=0;j<6;j++){
                        int y=192+j*13,iv=d.ivs().get(j),ev=d.evs().get(j);
                        g.fill(x+5,y-2,x+cw-5,y+10,j%2==0?0xff273740:0xff202b32);
                        line(g,cw>=200?FULL_STATS[j]:LABELS[j],x+7,y,labelW-2,DETAIL_COLORS[j]);
                        if(iv==31)g.fill(sx,y-1,sx+sw-2,y+9,0xff245344);
                        line(g,""+iv,sx+2,y,sw-4,iv==31?GREEN:TEXT);
                        if(ev>=252)g.fill(sx+sw,y-1,sx+2*sw-2,y+9,0xff24434d);
                        line(g,""+ev,sx+sw+2,y,sw-4,ev>=252?ACCENT:TEXT);
                        int color=TEXT;
                        if(details.size()==2){var other=details.get(1-i);if(d.level()==other.level()&&d.stats().get(j)>other.stats().get(j))color=GREEN;}
                        line(g,""+d.stats().get(j),sx+2*sw+2,y,sw-4,color);
                    }
                    line(g,"EV "+d.totalEV()+" / 510",x+7,272,cw-14,ACCENT);
                    meter(g,x+7,283,cw-14,3,d.totalEV(),510,ACCENT);
                    panel(g,x,294,cw,94,EDGE);
                    pcHeader(g,x+1,295,cw-2,15);
                    line(g,"OBJET ET ATTAQUES",x+7,299,cw-14,ACCENT);
                    line(g,"Objet : "+(d.itemName().isEmpty()?"aucun":trans(d.itemKey(),d.itemName())),x+7,315,cw-14,GOLD);
                    for(int j=0;j<d.attacks().size();j++){
                        var attack=d.attacks().get(j);int y=328+j*13;
                        String pp=attack.pp()+"/"+attack.maxPp();int pw=font.width(pp);
                        g.fill(x+5,y-1,x+cw-5,y+11,0xff202b32);
                        line(g,trans(attack.key(),attack.name()),x+7,y,cw-pw-20,TEXT);
                        g.drawString(font,pp,x+cw-7-pw,y,attack.pp()==0?GOLD:MUTED,false);
                    }
                    if(d.attacks().isEmpty())line(g,"Aucune attaque",x+7,330,cw-14,MUTED);
                }
            }finally{g.pose().popPose();g.disableScissor();}
        }
        sectionFooter(g,details.size()==2?"Statistiques comparées au même niveau uniquement • molette : défiler":"IV / EV / statistiques réelles • molette : défiler");
        super.render(g,mx,my,delta);
    }
'''+s[b:]
swap('Math.max(0,334-(height-20))','Math.max(0,detailBottom()-(height-20))')
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc14','0.1.0-rc15'))
print('NEXUS RC15 detailed Pokemon cards and independent shiny/favorite badges applied')
