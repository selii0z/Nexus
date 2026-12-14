from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)
swap('    private UUID inspectedId;', '''    private UUID inspectedId;
    private static final ResourceLocation PC_BASE=ResourceLocation.fromNamespaceAndPath("cobblemon","textures/gui/pc/pc_base.png");
    private static final ResourceLocation PC_PORTRAIT=ResourceLocation.fromNamespaceAndPath("cobblemon","textures/gui/pc/portrait_background.png");
    private void textureRegion(GuiGraphics g,ResourceLocation texture,int x,int y,int w,int h,int u,int v,int rw,int rh,int tw,int th){
        if(w<=0||h<=0||rw<=0||rh<=0)return;
        g.pose().pushPose();g.pose().translate(x,y,0);g.pose().scale(w/(float)rw,h/(float)rh,1);
        g.blit(texture,0,0,(float)u,(float)v,rw,rh,tw,th);g.pose().popPose();
    }
    private void pcHeader(GuiGraphics g,int x,int y,int w,int h){
        if(w<32||h<8)return;
        // Extract the central metal header of the installed Cobblemon PC texture.
        textureRegion(g,PC_BASE,x,y,18,h,77,7,18,18,349,205);
        textureRegion(g,PC_BASE,x+18,y,w-36,h,95,7,154,18,349,205);
        textureRegion(g,PC_BASE,x+w-18,y,18,h,249,7,18,18,349,205);
    }
    private void pcFrame(GuiGraphics g,int x,int y,int w,int h){
        if(w<10||h<10)return;
        g.fill(x,y,x+w,y+h,0xff121719);
        g.fill(x+1,y+1,x+w-1,y+h-1,0xff697173);
        g.fill(x+2,y+2,x+w-2,y+h-2,0xff353c3e);
        g.fill(x+4,y+4,x+w-4,y+h-4,0xff15292b);
        g.fill(x+5,y+5,x+w-5,y+h-5,0xff2a6265);
        // Pixel bevels keep edges legible at Minecraft GUI scale.
        g.fill(x+2,y+2,x+w-2,y+3,0xff899295);
        g.fill(x+2,y+3,x+3,y+h-2,0xff596467);
        g.fill(x+w-3,y+3,x+w-2,y+h-2,0xff242b2d);
        g.fill(x+2,y+h-3,x+w-2,y+h-2,0xff242b2d);
    }
    private boolean inlineTeam(){return gridX>12&&height>=380;}
    private final Map<String,ItemStack> partyPortraits=new HashMap<>();
    private void renderInlineTeam(GuiGraphics g,int x,int y,int w,int h){
        if(h<76)return;
        panel(g,x,y,w,h,0xff697173);
        pcHeader(g,x+1,y+1,w-2,16);
        line(g,"ÉQUIPE / "+team.size()+"-6",x+7,y+5,w-14,TEXT);
        int cw=(w-8)/3,ch=Math.min(39,(h-20)/2);
        var party=com.cobblemon.mod.common.client.CobblemonClient.INSTANCE.getStorage().getParty();
        for(int i=0;i<6;i++){
            int xx=x+4+(i%3)*cw,yy=y+19+(i/3)*ch;
            panel(g,xx,yy,cw-2,ch-2,teamSlot==i?ACCENT:0xff41494c);
            if(party==null||i>=party.getSlots().size())continue;
            var pokemon=party.get(i);
            if(pokemon==null){g.drawCenteredString(font,"–",xx+(cw-2)/2,yy+ch/2-4,MUTED);continue;}
            if(models){
                String k=pokemon.getSpecies().getResourceIdentifier()+"|"+String.join("|",new java.util.TreeSet<>(pokemon.getAspects()));
                if(partyPortraits.size()>128)partyPortraits.clear();
                var stack=partyPortraits.computeIfAbsent(k,key->PokemonItem.from(pokemon));
                int size=Math.min(cw-6,ch-13);
                if(size>0){g.pose().pushPose();g.pose().translate(xx+(cw-2-size)/2,yy+9,0);g.pose().scale(size/16f,size/16f,1);g.renderItem(stack,0,0);g.pose().popPose();}
            }
            line(g,"N"+pokemon.getLevel(),xx+3,yy+3,cw-14,TEXT);
            var gender=pokemon.getGender().name();
            ResourceLocation icon=gender.equals("MALE")?MALE_ICON:gender.equals("FEMALE")?FEMALE_ICON:null;
            if(icon!=null)g.blit(icon,xx+cw-10,yy+3,0f,0f,6,8,6,8);
        }
    }''')
# Restore the true native portrait background in the inspector.
swap('g.fill(x+5,y+21,x+w-5,y+21+portraitH,0xff152329);','''g.fill(x+5,y+21,x+w-5,y+21+portraitH,0xff14191b);
        textureRegion(g,PC_PORTRAIT,x+(w-portraitH)/2,y+21,portraitH,portraitH,0,0,66,66,66,66);''')
swap('g.fill(x+1,y+1,x+w-1,y+17,0xff293a41);','pcHeader(g,x+1,y+1,w-2,16);')
swap('int available=height-46-254;\n            if(available>=80){','''int available=height-46-254;
            if(inlineTeam()){
                renderInlineTeam(g,14,254,108,Math.min(104,available-3));
            }else if(available>=80){''')
# Use the PC metal header on the navigation rail as well.
swap('g.drawString(font,"TERMINAL",15,38,0xff79e4df,false);','pcHeader(g,10,31,116,18);\n            g.drawString(font,"TERMINAL",15,38,0xff79e4df,false);')
swap('g.fill(gridX-2,top-2,gridRight()+1,height-46,0xff3f6767);\n            g.fill(gridX-1,top-1,gridRight(),height-47,0xff203d40);','pcFrame(g,gridX-5,top-5,gridRight()-gridX+10,height-46-top+5);')
# True PC frame behind the screen with a turquoise recessed collection stage.
swap('g.fill(x+4,y+3,x+w-3,y+50,0xff183c40);','g.fill(x+4,y+3,x+w-3,y+50,0xff286b70);')
swap('g.fill(x+4,y+49,x+w-3,y+50,0xff345b5c);','g.fill(x+4,y+49,x+w-3,y+50,0xff3b8083);')
# Make the inline team panel a shortcut to the existing safe transfer screen.
swap('if(button==0&&canScrollBar()&&x>=scrollX()-2&&x<=scrollX()+5&&y>=top&&y<height-46){scrollingBar=true;scrollAt(y);return true;}','''if(button==0&&canScrollBar()&&x>=scrollX()-2&&x<=scrollX()+5&&y>=top&&y<height-46){scrollingBar=true;scrollAt(y);return true;}
        if(button==0&&!profilesOpen&&!genetics&&!organizing&&inlineTeam()&&x>=14&&x<122&&y>=254&&y<254+Math.min(104,height-46-254-3)){
            int h=Math.min(104,height-46-254-3),cw=(108-8)/3,ch=Math.min(39,(h-20)/2);
            if(y>=273&&x>=18&&x<18+cw*3){int i=(int)((x-18)/cw)+3*(int)((y-273)/ch);if(i>=0&&i<6)teamSlot=i;}
            openTeam();return true;
        }''')
# Use native textures only by reference, not by redistributing them.
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc3','0.1.0-rc4'))
print('NEXUS RC4 native PC frame and inline team applied')
