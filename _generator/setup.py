"""One-time preparation: template, passages, images and recordings for this site.

Usage: python -X utf8 -I _generator/setup.py <practice-dump.txt> <docx-images-dir> <audio-dir>
"""
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
dump = Path(sys.argv[1]).read_text(encoding='utf-8').split('\n')
imgs, audio = Path(sys.argv[2]), Path(sys.argv[3])

# ---- page template: the Units 7-8 one, with what these tests need added
tpl = (ROOT.parent / 'IELTS-Complete-4-5-Units-7-8' / '_generator' / 'template.html').read_text(encoding='utf-8')


def swap(old, new, count=1):
    global tpl
    if tpl.count(old) != count:
        sys.exit('template changed: %r found %d times' % (old[:60], tpl.count(old)))
    tpl = tpl.replace(old, new)


a, b = tpl.index('<!-- Made from'), tpl.index('<style>')
tpl = tpl[:a] + tpl[b:]
a, b = tpl.index('  <footer>'), tpl.index('</main>')
tpl = tpl[:a] + tpl[b:]

swap('<body>', '<body class="@@BODY@@">')
swap('</style>', '''/* questions */
.instr{margin:2px 0}
.instr:last-of-type{margin-bottom:10px}
.q{display:inline-block;max-width:100%}
.qn{display:inline-block;min-width:1.7em;color:var(--brand);font-weight:800}
.q .qn{min-width:0;margin-right:2px}
.box-title,.n-title{text-align:center;font-weight:800;margin:10px 0 8px}
table.form{width:100%;border-collapse:collapse;margin:0 0 4px}
table.form th,table.form td{border:1px solid var(--line-strong);padding:7px 10px;text-align:left;vertical-align:top}
table.form th{width:38%;font-weight:600;background:var(--page)}
table.form{table-layout:fixed}
table.form th,table.form td{overflow-wrap:break-word}
table.form .q input{max-width:calc(100% - 2em)}
@media (max-width:480px){table.form th{width:45%}table.form th,table.form td{padding:6px 7px;font-size:.93rem}}
.notes{border:1px solid var(--line-strong);border-radius:12px;padding:6px 14px;line-height:2.2}
.notes p{margin:6px 0}
.notes ul{margin:2px 0;padding-left:22px}
.notes ul.dash{list-style:"– "}
.n-sub{font-weight:800}
.n-sub2{font-weight:700;font-style:italic}
.qlist{display:grid;gap:14px}
.qlist .stem{margin:0 0 4px}
.qi.row{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:6px 12px;border-bottom:1px solid var(--line);padding-bottom:8px}
.ans{margin-left:1.7em}
.opts.col{flex-direction:column;align-items:flex-start}
.opts.col .opt{border-radius:12px;text-align:left}
.legend{list-style:none;padding:8px 12px !important;border:1px dashed var(--line-strong);border-radius:12px;background:var(--page)}
.legend li{margin:2px 0 !important}
.legend b{color:var(--brand);margin-right:6px}
.pairrow{display:flex;flex-wrap:wrap;gap:8px 18px}
.hint{margin:6px 0 0;font-size:.88rem;color:var(--muted)}
.egline{margin:0}
.box .w.used{opacity:.55;text-decoration:line-through}
ol.flow{list-style:none;padding-left:0 !important}
ol.flow li{border:1px solid var(--line-strong);border-radius:12px;padding:8px 14px;text-align:center;margin:0 0 30px !important;position:relative;line-height:2.2}
ol.flow li:not(:last-child)::after{content:"\\2193";position:absolute;left:50%;bottom:-32px;transform:translateX(-50%);color:var(--brand);font-weight:800;font-size:1.3rem;line-height:30px}
.pic{margin:8px 0 12px}
.pic img{display:block;width:100%;height:auto;max-width:520px;margin:0 auto;border-radius:10px;background:#fff}
.pic.wide img{max-width:100%}
.pic figcaption{font-size:.82rem;color:var(--muted);text-align:center;margin-top:4px}
/* listening: the recording stays on screen while answering */
.player{position:sticky;top:0;z-index:6;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:10px 14px;margin-bottom:14px;display:flex;flex-wrap:wrap;align-items:center;gap:6px 14px;font-weight:700}
.player audio{flex:1 1 260px;width:100%;min-width:0}
.listening .tabs{position:static}
/* reading: passage and questions side by side on a wide screen */
.reading .wrap{max-width:1240px}
.split{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:14px;align-items:start}
.passage{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px 20px;margin-bottom:14px}
.passage h3{color:var(--heading);font-size:1.25rem;margin:0 0 4px}
.passage .standfirst{font-style:italic;color:var(--muted);margin:0 0 8px}
.passage p{margin:0 0 12px}
.passage .pic img{max-width:340px}
.passage .pl{color:var(--brand);font-size:1.05rem;margin-right:6px}
.qs{min-width:0}
.jump{display:none}
@media (min-width:960px) and (min-height:720px){
  .split>.passage,.split>.qs{max-height:calc(100vh - 100px);overflow-y:auto}
  .split>.passage{margin-bottom:0}
}
@media (max-width:959px){
  .split{grid-template-columns:minmax(0,1fr)}
  .jump{display:inline-block;font-weight:700;margin-bottom:8px}
  .qs{scroll-margin-top:8px}
}
</style>''')

# phone numbers are compared as digits only; "choose TWO letters" counts each letter once
swap('function isRight(el, v){ var n = norm(v); return n !== "" && answers(el).some(function(a){ return norm(a) === n; }); }\n'
     'function show(el){ return answers(el)[0]; }',
     'function isRight(el, v){\n'
     '  var clean = el.hasAttribute("data-num") ? function(s){ return String(s == null ? "" : s).replace(/[\\s().+-]/g, ""); } : norm;\n'
     '  var n = clean(v); return n !== "" && answers(el).some(function(a){ return clean(a) === n; });\n'
     '}\n'
     'function show(el){ return el.hasAttribute("data-pair") ? answers(el).join(" and ") + " (in any order)" : answers(el)[0]; }')
swap('  var right = 0, list = items(blk), res = [];\n', '  var right = 0, list = items(blk), res = [], used = {};\n')
swap('    var okv = isRight(el, el.value);\n',
     '    var okv = isRight(el, el.value), pair = el.getAttribute("data-pair");\n'
     '    if (pair && okv) { var seen = pair + " " + norm(el.value); if (used[seen]) okv = false; used[seen] = true; }\n')

swap(' Please complete every part of the test (Unit 7 review, Unit 8 review and the Progress test) before you submit.',
     ' Please answer every question before you submit.')
swap('This test is compulsory. When you finish, your score and your answers are sent to your teacher under this name.',
     'When you finish, your score and your answers are sent to your teacher under this name.')
swap(', the same name as on the Reading and Listening pages.', ', the same name as on your other tests.')

# opening the page starts at the top: the address gets its #section only once a tab is chosen
swap('  try { history.replaceState(null, "", "#" + id); } catch (e) {}\n',
     '  if (ready) try { history.replaceState(null, "", "#" + id); } catch (e) {}\n')
swap('openSec((location.hash || "").slice(1) || (state.last || ""));\n',
     'var ready = false;\nopenSec((location.hash || "").slice(1) || (state.last || ""));\nready = true;\n')

# links that jump to the questions, and only one recording playing at a time
swap('/* ---- tabs ---- */', '''$$("[data-jump]").forEach(function(a){
  a.addEventListener("click", function(e){ e.preventDefault(); document.getElementById(a.getAttribute("data-jump")).scrollIntoView(); });
});
document.addEventListener("play", function(e){
  $$("audio").forEach(function(a){ if (a !== e.target) a.pause(); });
}, true);

/* ---- tabs ---- */''')
(HERE / 'template.html').write_text(tpl, encoding='utf-8', newline='\n')


# ---- passages, straight from the teacher's file (1-based line numbers of the text dump)
def line(n):
    return dump[n - 1].strip()


def passage(title, standfirst, first, last, img, w, h, alt, lettered=False):
    paras = [line(n) for n in range(first, last + 1)]
    if lettered:
        if [p.split('\t')[0] for p in paras] != list('ABCDEFGH'):
            sys.exit('passage 2 letters not as expected')
        paras = [p.split('\t', 1)[1] for p in paras]
    return dict(title=line(title), standfirst=line(standfirst), paragraphs=paras, img=img, w=w, h=h, alt=alt, lettered=lettered)


passages = {
    '1': passage(81, 82, 84, 91, 'windmill.jpg', 734, 870, 'A man climbing a home-made windmill tower'),
    '2': passage(128, 129, 131, 138, 'chamonix.jpg', 765, 672, 'Skiers in Chamonix with snowy mountains behind', lettered=True),
    '3': passage(175, 176, 178, 187, 'printing.jpg', 671, 563, 'An old picture of people looking at a page next to a printing press'),
}
(HERE / 'passages.json').write_text(json.dumps(passages, ensure_ascii=False, indent=1), encoding='utf-8', newline='\n')

# ---- files
(ROOT / 'images').mkdir(exist_ok=True)
for src, dst in (('image1.jpg', 'orana-plan.jpg'), ('image2.jpg', 'course-charts.jpg'), ('image3.jpg', 'course-graphs.jpg'),
                 ('image4.jpg', 'windmill.jpg'), ('image5.jpg', 'chamonix.jpg'), ('image6.jpg', 'printing.jpg')):
    shutil.copyfile(imgs / src, ROOT / 'images' / dst)
(ROOT / 'audio').mkdir(exist_ok=True)
for n in range(1, 5):
    shutil.copyfile(audio / ('part%d.mp3' % n), ROOT / 'audio' / ('section-%d.mp3' % n))
print('ready')
