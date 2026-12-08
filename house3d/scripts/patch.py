import pathlib
p=pathlib.Path('build.py'); s=p.read_text(encoding='utf-8')
a=s.index("\n<style>"); b=s.index('HTML = r"""')
jstail = "\naddEventListener('resize',()=>{camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight);});\nsetTimeout(()=>{const l=$('load');l.style.opacity=0;setTimeout(()=>l.remove(),700);},600);\n\"\"\"\n"
s=s[:a]+jstail+s[b:]
html=pathlib.Path('template.htm').read_text(encoding='utf-8')
a=s.index('HTML = r"""'); b=s.index('html = (HTML.replace(')
s=s[:a]+'HTML = r"""'+html+'"""\n\n'+s[b:]
p.write_text(s,encoding='utf-8')
