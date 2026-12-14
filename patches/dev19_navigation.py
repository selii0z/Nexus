from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)
swap('    private int gridMode=0;', '''    private int gridMode=0;
    private boolean viewsOpen=false;
    private boolean scrollingBar=false;
    private int fullRows(){return Math.max(1,(height-top-46)/rowHeight());}
    private int maxScroll(){return Math.max(0,(Math.max(0,count())+Math.max(1,columns)-1)/Math.max(1,columns)-fullRows());}
    private boolean canScrollBar(){return !smartOpen&&!teamOpen&&!detailsOpen&&!profilesOpen&&!genetics&&!organizing&&!viewsOpen&&height>top+46&&maxScroll()>0;}
    private void scrollAt(double y){
        int track=height-top-46,rows=maxScroll()+fullRows();
        int thumb=Math.min(track,Math.max(9,track*fullRows()/Math.max(1,rows)));
        int range=track-thumb;
        if(range>0)scroll=(int)Math.round(maxScroll()*Math.max(0,Math.min(1,(y-top-thumb/2.0)/range)));
        clampScroll();
    }
    private void openViews(){viewsOpen=true;rebuildWidgets();}
    private void chooseView(int mode){
        compact=mode==3;gridMode=compact?0:mode;viewsOpen=false;scroll=0;rebuildWidgets();
    }
    private String modeTitle(int mode){return switch(mode){case 1->"Grande grille";case 2->"Mosaïque";case 3->"Élevage";default->"Grille standard";};}
    private void initViews(){
        btn("Retour",12,29,100,()->{viewsOpen=false;rebuildWidgets();});
        int w=Math.max(1,(width-28)/2),h=Math.max(32,Math.min(94,(height-84)/2-4));
        for(int i=0;i<4;i++){final int mode=i;int x=12+(i%2)*(w+4),y=56+(i/2)*(h+4);
            var b=new Button(x,y,w,h,Component.literal(modeTitle(i)),button->chooseView(mode),supplier->supplier.get()){
                @Override protected void renderWidget(GuiGraphics g,int mx,int my,float delta){
                    int xx=getX(),yy=getY(),ww=getWidth(),hh=getHeight();
                    boolean selected=compact?mode==3:mode==gridMode;
                    panel(g,xx,yy,ww,hh,selected||isHoveredOrFocused()?ACCENT:EDGE);
                    if(selected)g.fill(xx+1,yy+1,xx+4,yy+hh-1,ACCENT);
                    line(g,(selected?"✓ ":"")+modeTitle(mode),xx+8,yy+7,ww-16,selected?ACCENT:TEXT);
                    String hint=switch(mode){case 1->"Portraits et détails agrandis";case 2->"Maximum de Pokémon à l’écran";case 3->"Comparaison rapide des six IV";default->"Portraits, nature, talent et IV";};
                    if(hh>=42)line(g,hint,xx+8,yy+19,ww-16,MUTED);
                    if(hh>=64){
                        int n=mode==1?3:mode==2?8:mode==3?1:4,rows=mode==3?3:2;
                        int pw=Math.min(ww-16,240),ph=hh-36;
                        int tw=Math.max(2,pw/n),th=Math.max(2,ph/rows);
                        for(int row=0;row<rows;row++)for(int col=0;col<n;col++){
                            int sx=xx+8+col*tw,sy=yy+31+row*th;
                            g.fill(sx,sy,sx+Math.max(1,tw-2),sy+Math.max(1,th-2),0xff345060);
                            if(mode==3){for(int j=0;j<6;j++){int ix=sx+tw/2+j*Math.max(1,tw/13);g.fill(ix,sy+2,ix+2,sy+Math.max(3,th-4),j==2?MUTED:GREEN);}}
                            else if(tw>=10)g.fill(sx+tw/2-2,sy+2,sx+tw/2+2,sy+Math.max(3,th-4),col%3==0?GOLD:ACCENT);
                        }
                    }
                }
            };
            addRenderableWidget(b);
        }
    }
    private void renderViews(GuiGraphics g,int mx,int my,float delta){
        sectionHeader(g,"MODES D’AFFICHAGE","");
        sectionFooter(g,"Le mode change uniquement la présentation de tes Pokémon.");
        super.render(g,mx,my,delta);
    }''')
assert s.count('this::cycleView);')==3
s=s.replace('this::cycleView);','this::openViews);')
swap('        zoneButton=null;\n        if(smartOpen)', '        zoneButton=null;scrollingBar=false;\n        if(viewsOpen){initViews();return;}\n        if(smartOpen)')
swap('        if(smartOpen){renderSmart(g,mx,my,delta);return;}', '        if(viewsOpen){renderViews(g,mx,my,delta);return;}\n        if(smartOpen){renderSmart(g,mx,my,delta);return;}')
swap('private void clampScroll(){scroll=Math.max(0,Math.min(scroll,Math.max(0,(Math.max(0,count())+Math.max(1,columns)-1)/Math.max(1,columns)-visibleRows)));}', 'private void clampScroll(){scroll=Math.max(0,Math.min(scroll,maxScroll()));}')
swap('int thumb=Math.min(track,Math.max(9,track*visibleRows/totalRows));\n            int offset=(track-thumb)*scroll/Math.max(1,totalRows-visibleRows);','int thumb=Math.min(track,Math.max(9,track*fullRows()/totalRows));\n            int offset=(track-thumb)*scroll/Math.max(1,maxScroll());')
swap('if(totalRows>visibleRows&&track>0&&visibleRows>0)', 'if(maxScroll()>0&&track>0&&visibleRows>0)')
swap('        if(smartOpen||teamOpen||detailsOpen)return super.mouseClicked(x,y,button);','''        if(viewsOpen||smartOpen||teamOpen||detailsOpen)return super.mouseClicked(x,y,button);
        if(button==0&&canScrollBar()&&x>=width-10&&x<=width-2&&y>=top&&y<height-46){scrollingBar=true;scrollAt(y);return true;}''')
swap('    @Override public boolean mouseScrolled(double x,double y,double horizontal,double vertical){if(smartOpen||teamOpen)', '''    @Override public boolean mouseDragged(double x,double y,int button,double dx,double dy){
        if(button==0&&scrollingBar&&canScrollBar()){scrollAt(y);return true;}
        return super.mouseDragged(x,y,button,dx,dy);
    }
    @Override public boolean mouseReleased(double x,double y,int button){
        if(button==0&&scrollingBar){scrollingBar=false;return true;}
        return super.mouseReleased(x,y,button);
    }
    @Override public boolean mouseScrolled(double x,double y,double horizontal,double vertical){if(viewsOpen||smartOpen||teamOpen)''')
swap('top=(advanced?210:122)+(gridX==12?24:0);','top=(advanced?210:122)+(gridX==12?24:0)+(compact?12:0);')
swap('        int a=start()+scroll*columns,end=Math.min(start()+count(),a+visibleRows*columns);','''        if(compact){
            int middle=gridX+cardW/3,sx=gridX+cardW*2/3;
            line(g,"POKÉMON",gridX+6,top-12,cardW/3-12,MUTED);
            line(g,"NATURE / TALENT",middle,top-12,cardW/3-6,MUTED);
            for(int j=0;j<6;j++)line(g,LABELS[j],sx+j*Math.max(1,(cardW/3-5)/6),top-12,Math.max(1,(cardW/3-5)/6-2),MUTED);
        }
        int a=start()+scroll*columns,end=Math.min(start()+count(),a+visibleRows*columns);''')
swap('if(nav)drawNavIcon(g,navKind(label),x+6,y+5,chosen||hot?ACCENT:0xff94aeb8);','if(nav)drawNavIcon(g,navKind(label),x+6,y+5,chosen||hot?ACCENT:0xff94aeb8);')
# Avoid navigation/toolbar overlap when scaled GUI is narrow.
swap('int tabW=Math.max(1,(width-24)/8);','int tabW=Math.max(1,(width-24)/8);')
# Smart categories and selection labels remain independent of Cobblemon positions.
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-dev18','0.1.0-dev19'))
print('NEXUS DEV19 direct view menu and scroll fixes applied')
