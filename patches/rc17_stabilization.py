from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
p=root/'src/main/java/fr/nexus/client/NexusScreen.java'
s=p.read_text()
def swap(a,b):
    global s
    assert s.count(a)==1, f'Anchor absent or ambiguous: {a[:110]}'
    s=s.replace(a,b,1)

# Align scissor coordinates, text and portrait positions during details scrolling.
# The portrait renderer uses nested scissor rectangles in absolute GUI coordinates.
a=s.index('    private void renderDetails(')
b=s.index('    private boolean profilesOpen',a)
part=s[a:b]
assert 'g.pose().translate(0,-detailScroll,0);' in part
part=part.replace('g.enableScissor(0,53,width,height-20);g.pose().pushPose();g.pose().translate(0,-detailScroll,0);','g.enableScissor(0,53,width,height-20);\n            int dy=-detailScroll;')
part=part.replace('}finally{g.pose().popPose();g.disableScissor();}','}finally{g.disableScissor();}')
# Each anchor is a Y coordinate, not a width, height, color or UV position.
anchors=[
('panel(g,12,56,','panel(g,12,56+dy,'),
('20,69,width-40','20,69+dy,width-40'),
('panel(g,x,54,','panel(g,x,54+dy,'),
('pcHeader(g,x+1,55,','pcHeader(g,x+1,55+dy,'),
('x+7,58,cw-14','x+7,58+dy,cw-14'),
('genderIcon(g,p,x+cw-12,59)','genderIcon(g,p,x+cw-12,59+dy)'),
('x+7,59,cw-27','x+7,59+dy,cw-27'),
('PC_PORTRAIT,x+6,76,','PC_PORTRAIT,x+6,76+dy,'),
('portraitAt(g,p,x+8,78,','portraitAt(g,p,x+8,78+dy,'),
('shinyBadge(g,x+7,77,','shinyBadge(g,x+7,77+dy,'),
('drawNavIcon(g,9,x+7,90,','drawNavIcon(g,9,x+7,90+dy,'),
('drawLock(g,x+7,102,','drawLock(g,x+7,102+dy,'),
('tx,77,tw','tx,77+dy,tw'),
('tx,89,tw','tx,89+dy,tw'),
('tx,101,tw','tx,101+dy,tw'),
('tx,113,tw','tx,113+dy,tw'),
('tx,125,tw','tx,125+dy,tw'),
('meter(g,x+7,145,','meter(g,x+7,145+dy,'),
('panel(g,x,158,','panel(g,x,158+dy,'),
('pcHeader(g,x+1,159,','pcHeader(g,x+1,159+dy,'),
('x+7,163,cw-14','x+7,163+dy,cw-14'),
('x+7,180,labelW-2','x+7,180+dy,labelW-2'),
('sx+j*sw,180,','sx+j*sw,180+dy,'),
('int y=192+j*13,','int y=192+dy+j*13,'),
('x+7,272,cw-14','x+7,272+dy,cw-14'),
('meter(g,x+7,283,','meter(g,x+7,283+dy,'),
('panel(g,x,294,','panel(g,x,294+dy,'),
('pcHeader(g,x+1,295,','pcHeader(g,x+1,295+dy,'),
('x+7,299,cw-14','x+7,299+dy,cw-14'),
('x+7,315,cw-14','x+7,315+dy,cw-14'),
('int y=328+j*13;','int y=328+dy+j*13;'),
('x+7,330,cw-14','x+7,330+dy,cw-14')]
for old,new in anchors:
    assert part.count(old)==1,old
    part=part.replace(old,new,1)
# The detail payload is the source of truth for the IV headline, not the older grid.
part=part.replace('line(g,p.perfect()+"/6 IV • "+p.total()+"/186",tx,77+dy,tw,p.perfect()==6?GREEN:ACCENT);','''int perfect=(int)d.ivs().stream().filter(iv->iv==31).count();
                    int total=d.ivs().stream().mapToInt(Integer::intValue).sum();
                    line(g,perfect+"/6 IV • "+total+"/186",tx,77+dy,tw,perfect==6?GREEN:ACCENT);''')
s=s[:a]+part+s[b:]

# Prevent stale navigation cards after an incoming snapshot. Apply already
# invalidates organizationCounts; preserve the typed number on rebuild.
swap('''if(smartOpen)smartCounts=SmartViews.counts(data,smartGoal);if(genetics)updateGenetics();''','''if(smartOpen)smartCounts=SmartViews.counts(data,smartGoal);if(genetics)updateGenetics();
            if(jumpOpen)rebuildWidgets();''')
swap('''if(folderJump())jumpFolders=folders.stream().sorted(String.CASE_INSENSITIVE_ORDER).toList();
        jumpValue=""+jumpCurrent();''','''if(folderJump())jumpFolders=folders.stream().sorted(String.CASE_INSENSITIVE_ORDER.thenComparing(java.util.Comparator.naturalOrder())).toList();
        jumpValue=""+jumpCurrent();''')
# Never show stale counts as current while a new multipart snapshot arrives.
swap('sectionFooter(g,jumpNotice.isEmpty()?"Entrée : valider • aucune modification du stockage":jumpNotice);','''sectionFooter(g,loading?"Actualisation du PC • compteurs provisoires":
            jumpNotice.isEmpty()?"Entrée : valider • aucune modification du stockage":jumpNotice);''')
# Skip expensive offscreen portraits during detail scrolling.
swap('if(models)portraitAt(g,p,x+8,78+dy,(ps-4)/16f);','if(models&&78+dy+ps>53&&78+dy<height-20)portraitAt(g,p,x+8,78+dy,(ps-4)/16f);')
p.write_text(s)
for f in ['build.gradle','src/main/resources/META-INF/neoforge.mods.toml']:
    q=root/f
    q.write_text(q.read_text().replace('0.1.0-rc16','0.1.0-rc17'))
print('NEXUS RC17 detail clipping and snapshot navigation stabilization applied')
