from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# Page-scoped selection, using UUIDs and the current filtered ordering.
swap('    private UUID inspectedId;', '''    private UUID inspectedId,rangeAnchor;
    private List<PokemonRow> currentPageRows(){
        int from=Math.max(0,Math.min(shown.size(),start()));
        int to=Math.max(from,Math.min(shown.size(),from+count()));
        return shown.subList(from,to);
    }
    private boolean storageShortcuts(){
        return !loading&&!quickFiltersOpen&&!viewsOpen&&!smartOpen&&!teamOpen&&!detailsOpen&&!profilesOpen&&!genetics&&!organizing;
    }
    private void navigatePage(int target){
        page=Math.max(0,Math.min(pages()-1,target));
        scroll=0;rangeAnchor=null;
    }
    @Override public boolean keyPressed(int key,int scanCode,int modifiers){
        // Never intercept typing, text selection or navigation within a text field.
        if(!storageShortcuts()||getFocused() instanceof EditBox)
            return super.keyPressed(key,scanCode,modifiers);
        if(Screen.hasControlDown()&&!Screen.hasAltDown()&&!Screen.hasShiftDown()){
            if(key==org.lwjgl.glfw.GLFW.GLFW_KEY_A){
                selection.select(currentPageRows(),false);rangeAnchor=null;updateSummary();
                notice="Page courante sélectionnée (les autres pages sont désélectionnées).";return true;
            }
            if(key==org.lwjgl.glfw.GLFW.GLFW_KEY_D){
                selection.clear();rangeAnchor=null;updateSummary();notice="Sélection effacée.";return true;
            }
        }
        if(!Screen.hasControlDown()&&!Screen.hasAltDown()&&!Screen.hasShiftDown()){
            if(key==org.lwjgl.glfw.GLFW.GLFW_KEY_PAGE_UP){navigatePage(page-1);return true;}
            if(key==org.lwjgl.glfw.GLFW.GLFW_KEY_PAGE_DOWN){navigatePage(page+1);return true;}
            if(key==org.lwjgl.glfw.GLFW.GLFW_KEY_HOME){navigatePage(0);return true;}
            if(key==org.lwjgl.glfw.GLFW.GLFW_KEY_END){navigatePage(pages()-1);return true;}
        }
        return super.keyPressed(key,scanCode,modifiers);
    }''')
swap('if(button==0){inspectedId=p.id();selection.toggle(p.id());updateSummary();}','''if(button==0){
                inspectedId=p.id();
                if(Screen.hasShiftDown()&&rangeAnchor!=null&&selection.addRange(currentPageRows(),rangeAnchor,p.id())){
                    notice="Plage de Pokémon ajoutée à la sélection.";
                }else{selection.toggle(p.id());rangeAnchor=p.id();}
                updateSummary();
            }''')
swap('private void apply(boolean reset){region=', 'private void apply(boolean reset){rangeAnchor=null;region=')
swap('btn("<",12,height-24,28,()->{page=Math.max(0,page-1);scroll=0;});btn(">",width-40,height-24,28,()->{page=Math.min(pages()-1,page+1);scroll=0;});','btn("<",12,height-24,28,()->navigatePage(page-1));btn(">",width-40,height-24,28,()->navigatePage(page+1));')
# Explicitly clear any old range anchor after a bulk selection.
s=s.replace('selection.select(shown,false);updateSummary();','selection.select(shown,false);rangeAnchor=null;updateSummary();')
s=s.replace('selection.select(shown.stream().filter(p->!protectedForRelease(p)).toList(),false);updateSummary();','selection.select(shown.stream().filter(p->!protectedForRelease(p)).toList(),false);rangeAnchor=null;updateSummary();')
s=s.replace('selection.clear();updateSummary();','selection.clear();rangeAnchor=null;updateSummary();')
swap('Clic gauche : sélectionner • droit : favori • molette : fiche','Clic : sélection • Maj+clic : plage • Ctrl+A : page • Ctrl+D : annuler • molette : fiche')
p.write_text(s)

# Pure selection method, testable without Minecraft. Never touches storage.
p=root/'src/main/java/fr/nexus/core/Selection.java'
s=p.read_text()
swap('    public void toggle(UUID id){if(!ids.remove(id))ids.add(id);}', '''    public void toggle(UUID id){if(!ids.remove(id))ids.add(id);}
    /** Add an inclusive range in the supplied, current page order. No mutation if either endpoint is absent. */
    public boolean addRange(List<PokemonRow> rows,UUID anchor,UUID target){
        if(anchor==null||target==null)return false;
        int a=-1,b=-1;
        for(int i=0;i<rows.size();i++){
            UUID id=rows.get(i).id();
            if(anchor.equals(id))a=i;
            if(target.equals(id))b=i;
        }
        if(a<0||b<0)return false;
        for(int i=Math.min(a,b);i<=Math.max(a,b);i++)ids.add(rows.get(i).id());
        return true;
    }''')
p.write_text(s)
p=root/'tests/SelectionTest.java'
s=p.read_text()
swap('  s.select(all,true);','''  assert s.addRange(all,b.id(),d.id())&&s.size()==3&&!s.contains(a.id());
  assert s.addRange(all,c.id(),a.id())&&s.size()==4;
  assert !s.addRange(List.of(a,b),a.id(),d.id())&&s.size()==4;
  s.clear();assert !s.addRange(all,null,a.id())&&s.size()==0;
  assert s.addRange(List.of(d,c),c.id(),d.id())&&s.size()==2;
  s.clear();assert s.addRange(all,b.id(),b.id())&&s.size()==1&&s.contains(b.id());
  s.clear();
  s.select(all,true);''')
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc10','0.1.0-rc11'))
print('NEXUS RC11 safe page selection and keyboard navigation applied')
