"""Builds the Complete IELTS 4-5 practice test and Units 9-10 progress test pages.

Usage: python -X utf8 -I _generator/build.py   (run from the site folder)
Reading passages come from _generator/passages.json; questions and keys are below.
Fails loudly if a question has no key or a key has no question.
"""
import html as H
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TPL = (HERE / 'template.html').read_text(encoding='utf-8')


def patch(old, new):
    global TPL
    if TPL.count(old) != 1:
        sys.exit('template changed: %r found %d times' % (old[:60], TPL.count(old)))
    TPL = TPL.replace(old, new)


# submitting marks the answers but does not show the correct ones: the student may try again first
patch('</style>', """/* progress test, Exercise 4: choices in equal columns under the sentence */
#x-abc .abc,#x-abc .opts{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;max-width:560px;margin:4px 0 2px 1.7em}
#x-abc .opt,#x-abc .egopt{border-radius:12px;padding:5px 10px;text-align:left;border:1px solid var(--line-strong)}
#x-abc .egopt{color:var(--muted);border-style:dashed}
#x-abc .egopt.on{color:var(--brand);border-color:var(--brand);font-weight:700}
.qlist .fix:empty{display:none}
@media (max-width:480px){#x-abc .abc,#x-abc .opts{grid-template-columns:minmax(0,1fr)}}
.fix.miss{color:var(--no)}
.redobar{position:fixed;left:0;right:0;bottom:0;z-index:20;background:var(--card);border-top:2px solid var(--brand);padding:10px 16px;display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:8px 14px;font-weight:700}
.redobar[hidden]{display:none}
body.redoing:not(.exam){padding-bottom:160px}
</style>""")
patch('  var right = 0, list = items(blk), res = [], used = {};\n',
      '  var right = 0, list = items(blk), res = [], used = {};\n'
      '  var hide = MODE === "test" && !(state.fin && state.fin.shown);\n')
patch('        if (!ok && norm(b.getAttribute("data-v")) === norm(show(el))) b.classList.add("answer");\n'
      '      });\n',
      '        if (!ok && !hide && norm(b.getAttribute("data-v")) === norm(show(el))) b.classList.add("answer");\n'
      '      });\n'
      '      if (fix) { fix.textContent = ok || !hide ? "" : v ? "✗" : "✗ not answered"; fix.classList.toggle("miss", !ok && hide); }\n')
patch('    if (fix) fix.textContent = okv ? "" : "→ " + show(el);\n',
      '    if (fix) { fix.textContent = okv ? "" : hide ? (el.value ? "✗" : "✗ not answered") : "→ " + show(el); fix.classList.toggle("miss", !okv && hide); }\n')
patch('    var sent = $("#res-sent"), retry = $("#res-retry");\n',
      '    var sent = $("#res-sent"), retry = $("#res-retry");\n    drawChoices();\n')
patch('  if (IS_TEST) {\n  $("#finish-btn")',
      (HERE / 'redo.js').read_text(encoding='utf-8') + '  if (IS_TEST) {\n  redoSetup();\n  $("#finish-btn")')
patch('When you finish, your answers are marked and sent to your teacher, and you cannot change them. Finish now?',
      'When you finish, your answers are marked and your score is sent to your teacher. Finish now?')
patch('    var m = mark();\n', '    var m = mark();\n    findMissed();\n')
patch('wrong: m.wrong, written: m.written, sent: false,', 'wrong: m.wrong, written: m.written, first: copy(state.v), sent: false,')
patch('    mark();\n    drawResult();\n    if (!state.fin.sent',
      '    markSubmitted();\n    if (state.fin.redo) startRedo(false);\n    drawResult();\n    if (!state.fin.sent')
PASSAGES = json.loads((HERE / 'passages.json').read_text(encoding='utf-8'))


def die(msg):
    sys.exit('BUILD ERROR: ' + msg)


# ---------------------------------------------------------------- answer keys
# Every list is "any one of these is right". Typed answers ignore capitals and punctuation.
LISTENING = {
    1: ['2 weeks', 'two weeks'],
    2: ['family room'],
    3: ['Shriver'],
    4: ['Scotland'],
    5: ['0131 9946 5723'],
    6: ['swimming', 'enjoy swimming'],
    7: ['clean', 'very clean'],
    8: ['too helpful'],
    9: ['polite'],
    10: ['bikes', 'bicycles'],
    11: ['welcome'],
    12: ['70 species', '70 different species', 'seventy species', 'seventy different species'],
    13: ['feed', 'hand-feed', 'hand feed', 'handfeed'],
    14: ['farmyard', 'farm-yard', 'farm yard'],
    15: ['exercise run'],
    16: ['B'], 17: ['G'], 18: ['E'], 19: ['C'], 20: ['H'],
    21: ['C'], 22: ['B'], 23: ['A'], 24: ['A'], 25: ['B'], 26: ['C'], 27: ['B'],
    28: ['lectures'],
    29: ['diagram'],
    30: ['margin', 'wide margin'],
    31: ['bus station'],
    32: ['city'],
    33: ['mass tourism'],
    34: ['international business'],
    35: ['impression', 'first impression'],
    36: ['areas', 'open areas'],
    37: ['stress'],
    38: ['roof'],
    39: ['gardens', 'garden', 'shaded gardens', 'shaded garden'],
    40: ['energy', 'energy use'],
}
READING = {
    1: ['physics', 'basic physics'],
    2: ['model', 'small model'],
    3: ['scrap yards', 'scrapyards', 'scrap-yards'],
    4: ['bath pipe', 'pipe'],
    5: ['tractor fan'],
    6: ['FALSE'], 7: ['FALSE'], 8: ['NOT GIVEN'], 9: ['TRUE'], 10: ['TRUE'],
    11: ['39 feet'],
    12: ['kerosene'],
    13: ['science'],
    14: ['C'], 15: ['G'], 16: ['A'], 17: ['H'], 18: ['E'],
    19: ['A', 'D'], 20: ['A', 'D'],
    21: ['D', 'E'], 22: ['D', 'E'],
    23: ['explorers'],
    24: ['summer', 'summer season'],
    25: ['ice rink'],
    26: ['glaciers', 'melting glaciers'],
    27: ['B'], 28: ['D'], 29: ['C'], 30: ['D'], 31: ['A'],
    32: ['NOT GIVEN'], 33: ['YES'], 34: ['YES'], 35: ['NO'], 36: ['NO'],
    37: ['D'], 38: ['F'], 39: ['A'], 40: ['E'],
}


# ---------------------------------------------------------------- controls
def attr(v):
    return H.escape(v, quote=True)


def ans_attr(answers):
    return attr(json.dumps(answers, ensure_ascii=False))


def option_row(v, label):
    """Only the letter is a button; the words stay ordinary text, so they can be highlighted."""
    return ('<div class="orow"><button type="button" class="opt" data-v="%s" aria-pressed="false" aria-label="%s">%s</button>'
            '<span class="otext">%s</span></div>') % (attr(v), attr('%s. %s' % (v, label)), H.escape(v), H.escape(label))


class Page:
    """Makes the controls of one page and remembers which question numbers were used."""

    def __init__(self, prefix, key):
        self.prefix, self.key, self.used = prefix, key, []

    def _take(self, n):
        if n in self.used or n not in self.key:
            die('%s: question %s used twice or without a key' % (self.prefix, n))
        self.used.append(n)
        return '%s-%d' % (self.prefix, n), self.key[n]

    def text(self, n, size='', digits=False, number=True):
        cid, ans = self._take(n)
        return ('<span class="q">%s<input class="gap %s" type="text" autocomplete="off" autocapitalize="off" '
                'spellcheck="false" data-id="%s" data-ans=\'%s\'%s aria-label="Answer %d"><span class="fix" data-for="%s"></span></span>'
                ) % ('<b class="qn">%d</b>' % n if number else '', size, cid, ans_attr(ans), ' data-num="1"' if digits else '', n, cid)

    def select(self, n, options, pair=None, number=True):
        cid, ans = self._take(n)
        opts = ''.join('<option value="%s">%s</option>' % (attr(o), H.escape(o)) for o in options)
        return ('<span class="q">%s<select class="gap" data-id="%s" data-ans=\'%s\'%s aria-label="Answer %d">'
                '<option value="">Choose…</option>%s</select><span class="fix" data-for="%s"></span></span>'
                ) % ('<b class="qn">%d</b>' % n if number else '', cid, ans_attr(ans),
                     ' data-pair="%s"' % pair if pair else '', n, opts, cid)

    def choice(self, n, options, column=False):
        """options: list of (value, label); label '' shows the value only."""
        cid, ans = self._take(n)
        if column:
            btns = ''.join(option_row(v, label) for v, label in options)
        else:
            btns = ''.join(
                '<button type="button" class="opt" data-v="%s">%s</button>' % (
                    attr(v), ('<b>%s</b>%s' % (H.escape(v), H.escape(label))) if label else H.escape(v))
                for v, label in options)
        return ('<div class="opts%s" role="radiogroup" data-id="%s" data-ans=\'%s\' aria-label="Question %d">%s</div>'
                '<span class="fix" data-for="%s"></span>') % (' col' if column else '', cid, ans_attr(ans), n, btns, cid)

    def pair(self, a, b, pair, options):
        """Choose TWO: options to click, plus the two hidden answers (questions a and b)."""
        slots = []
        for n in (a, b):
            cid, ans = self._take(n)
            opts = ''.join('<option value="%s">%s</option>' % (v, v) for v, _ in options)
            slots.append(('<span class="q"><b class="qn">%d</b><select class="gap" data-id="%s" data-ans=\'%s\' data-pair="%s" '
                          'aria-label="Answer %d" tabindex="-1"><option value=""></option>%s</select><b class="pickv" data-for="%s"></b>'
                          '<span class="fix" data-for="%s"></span></span>') % (n, cid, ans_attr(ans), pair, n, opts, cid, cid))
        return ('<div class="pick2" data-pairbox="%s" role="group" aria-label="Questions %d and %d">%s</div>'
                '<div class="pairslots">%s</div>') % (pair, a, b, ''.join(option_row(v, t) for v, t in options), ''.join(slots))

    def fill(self, template, **kw):
        """Replace {7} by the typed gap of question 7."""
        return re.sub(r'\{(\d+)\}', lambda m: self.text(int(m.group(1)), **kw), template)


def block(bid, head, body):
    return ('<div class="blk" data-blk="%s" data-checkable="1"><h3>%s</h3>%s'
            '<div class="actions"><span class="blk-score"></span></div></div>') % (bid, head, body)


def section(sid, title, lead, inner):
    return ('<section class="sec" id="%s" role="tabpanel" aria-label="%s">\n%s'
            '<div class="sec-score" aria-live="polite"></div>\n%s\n</section>') % (
        sid, title, '<p class="src sec-lead">%s</p>' % lead if lead else '', inner)


def instr(*lines):
    return '<div class="instr">%s</div>' % ''.join('<p>%s</p>' % x for x in lines)


TWO_NUM = 'Write <b>NO MORE THAN TWO WORDS AND/OR A NUMBER</b> for each answer.'
TWO = 'Write <b>NO MORE THAN TWO WORDS</b> for each answer.'


def rows(*pairs):
    return '<table class="form"><tbody>%s</tbody></table>' % ''.join(
        '<tr><th scope="row">%s</th><td>%s</td></tr>' % p for p in pairs)


def qlist(items):
    """items: (number, stem, control)."""
    return '<div class="qlist">%s</div>' % ''.join(
        '<div class="qi"><p class="stem"><b class="qn">%d</b> %s</p>%s</div>' % it for it in items)


def legend(pairs, key=False):
    """key: the TRUE / FALSE / NOT GIVEN explanation, shown in the instruction box as in the exam."""
    return '<ul class="legend%s">%s</ul>' % (' key' if key else '', ''.join('<li><b>%s</b> %s</li>' % p for p in pairs))


# ---------------------------------------------------------------- Listening
def player(n):
    return ('<div class="player"><span>Section %d recording</span>'
            '<audio controls preload="metadata" src="audio/section-%d.mp3">Your browser cannot play this recording.</audio></div>') % (n, n)


def listening():
    p = Page('l', LISTENING)
    letters9 = list('ABCDEFGHI')

    s1 = player(1) + block('l-b1', 'Questions 1–5', instr('Complete the form below.', TWO_NUM) + '''
<div class="box-title">HOTEL<br>Booking Form</div>''' + rows(
        ('Example', '<span class="eg">Answer</span>'),
        ('Arrival date:', '<span class="eg">23rd August</span>'),
        ('Length of stay:', p.text(1)),
        ('Type of accommodation:', p.text(2, 'w2')),
        ('Name:', p.fill('Mr and Mrs {3} and children')),
        ('Address:', p.fill('29 Tower Heights,<br>Dunbar,<br>{4}')),
        ('Postcode:', 'EH41 2GK'),
        ('Contact telephone:', p.text(5, 'w2', digits=True)),
        ('Purpose of trip:', 'holiday'),
    )) + block('l-b2', 'Questions 6–10', instr('Complete the form below.', TWO_NUM) + '''
<div class="box-title">Tourist Board<br>Questions for holidaymakers</div>''' + rows(
        ('Favourite activity:', p.text(6, 'w2')),
        ('Beaches:', p.fill('busy but {7}')),
        ('Shop staff:', p.fill('are sometimes {8}')),
        ('Waiters:', p.fill('{9} and quick')),
        ('Suggestions:', p.fill('need some {10} for hire')),
    ))

    s2 = player(2) + block('l-b3', 'Questions 11–15', instr('Complete the notes below.', TWO_NUM) + p.fill('''
<div class="notes">
<div class="n-title">ORANA WILDLIFE PARK</div>
<p class="n-sub">Facts about Orana</p>
<p>Orana means ‘{11}’.</p>
<p>The park has animals from a total of {12}.</p>
<p>The animals come from many parts of the world.</p>
<p class="n-sub">Things to do at Orana</p>
<p>{13} the giraffes at 12 or 3 p.m.</p>
<p>Touch the animals in the {14} (good for children).</p>
<p>Watch the cheetahs doing their {15} at 3.40.</p>
</div>''', size='w2')) + block('l-b4', 'Questions 16–20', instr(
        'Label the plan below.', 'Write the correct letter, <b>A–I</b>, next to questions 16–20.') +
        '<figure class="pic wide"><a href="images/orana-plan.jpg" target="_blank" rel="noopener">'
        '<img src="images/orana-plan.jpg" width="1462" height="677" alt="Plan of Orana Wildlife Park with places marked A to I"></a>'
        '</figure>' +
        '<div class="qlist two">' + ''.join(
            '<div class="qi row"><span><b class="qn">%d</b> %s</span>%s</div>' % (n, label, p.select(n, letters9, number=False))
            for n, label in ((16, 'New Zealand birds'), (17, 'African village'), (18, 'Picnic area'),
                             (19, 'Afternoon walkabout meeting place'), (20, 'Jomo’s Café'))) + '</div>')

    def mcq(n, stem, a, b, c):
        return (n, stem, p.choice(n, [('A', a), ('B', b), ('C', c)], column=True))

    def picq(n, stem, img, w, h, alt):
        return (n, stem, '<figure class="pic"><img src="images/%s" width="%d" height="%d" alt="%s"></figure>%s' % (
            img, w, h, alt, p.choice(n, [('A', ''), ('B', ''), ('C', '')])))

    s3 = player(3) + block('l-b5', 'Questions 21–27', instr('Choose the correct letter <b>A</b>, <b>B</b> or <b>C</b>.') + qlist([
        mcq(21, 'The students did the study skills course because', 'it was part of their syllabus.',
            'they needed it to prepare for an exam.', 'their tutor recommended it.'),
        mcq(22, 'Why did Sylvie and Daniel use a questionnaire?', 'Other students preferred the method.',
            'It reduced the preparation time.', 'More information could be obtained.'),
        mcq(23, 'How often did the students meet in class for the course?', 'once a week', 'twice a week', 'every weekday'),
        mcq(24, 'Why did Daniel like the course?', 'It improved his confidence.', 'It focused on economics articles.',
            'It encouraged him to read more books.'),
        mcq(25, 'What did the students like about Jenny?', 'her homework assignments', 'her choice of study material',
            'her style of teaching'),
        picq(26, 'Which chart below shows how useful students found the course in general?', 'course-charts.jpg', 976, 394,
             'Three pie charts labelled A, B and C. Each is split into very useful, useful and not useful.'),
        picq(27, 'Which graph below shows how useful students found the different parts of the course?', 'course-graphs.jpg', 993, 409,
             'Three bar graphs labelled A, B and C. Each compares speed reading, giving talks and note-taking.'),
    ])) + block('l-b6', 'Questions 28–30', instr('Complete the sentences.', 'Use <b>NO MORE THAN TWO WORDS</b> for each answer.') +
                p.fill('''<div class="notes">
<p>Good note-taking improves concentration during {28}.</p>
<p>Making notes with the help of a {29} is useful.</p>
<p>Having a {30} on note paper makes notes easier to read.</p>
</div>''', size='w2'))

    s4 = player(4) + block('l-b7', 'Questions 31–40', instr('Complete the notes below.', TWO) + p.fill('''
<div class="notes">
<div class="n-title">AIRPORT DESIGN</div>
<p>Can compare a past airport to a {31}.</p>
<p>Now, can compare an airport to a small {32}.</p>
<p class="n-sub">Reasons for changes</p>
<ul>
<li>Greater passenger numbers because of
  <ul class="dash"><li>{33} (e.g. package deals)</li><li>{34} (e.g. meetings)</li></ul></li>
<li>Need to create a good {35} of a country
  <ul class="dash"><li>airports called ‘gateways’</li></ul></li>
</ul>
<p class="n-sub">Types of change</p>
<p class="n-sub2">Inside the building</p>
<ul>
<li>many big {36} provide space and light (e.g. Beijing airport)</li>
<li>calm atmosphere with easy movement reduces {37} for passengers</li>
</ul>
<p class="n-sub2">The exterior of the building</p>
<ul>
<li>designed to match the surroundings, e.g.
  <ul class="dash"><li>the shape of the {38} on the Arctic Circle airport, Norway</li><li>the {39} outside airports in India and Thailand</li></ul></li>
<li>structural design reduces {40} and costs</li>
</ul>
</div>''', size='w2'))

    if sorted(p.used) != sorted(LISTENING):
        die('listening numbers: %r' % sorted(set(LISTENING) ^ set(p.used)))
    return [('s%d' % i, 'Section %d' % i, section('s%d' % i, 'Section %d · %s' % (i, q), '', body))
            for i, q, body in ((1, 'Questions 1–10', s1), (2, 'Questions 11–20', s2), (3, 'Questions 21–30', s3), (4, 'Questions 31–40', s4))]


# ---------------------------------------------------------------- Reading
def passage(n):
    d = PASSAGES[str(n)]
    out = ['<article class="passage" aria-label="Reading Passage %d">' % n,
           '<p class="part-q">Reading Passage %d</p>' % n,
           '<h3>%s</h3>' % H.escape(d['title']),
           '<p class="standfirst">%s</p>' % H.escape(d['standfirst']),
           '<figure class="pic"><img src="images/%s" width="%d" height="%d" alt="%s"></figure>' % (
               d['img'], d['w'], d['h'], attr(d['alt']))]
    for i, text in enumerate(d['paragraphs']):
        label = '<b class="pl">%s</b> ' % 'ABCDEFGH'[i] if d.get('lettered') else ''
        out.append('<p>%s%s</p>' % (label, H.escape(text)))
    out.append('</article>')
    return ''.join(out)


SPLITTER = ('<div class="splitter" role="separator" aria-orientation="vertical" aria-label="Resize the passage and the questions" '
            'aria-valuemin="20" aria-valuemax="80" aria-valuenow="50" tabindex="0"></div>')


def split(n, blocks):
    spend = ('<p class="spend">You should spend about 20 minutes on <b>Questions %s</b>, which are based on Reading Passage %d below.</p>'
             ) % (('1–13', '14–26', '27–40')[n - 1], n)
    return '<div class="split">%s%s<div class="qs" id="q%d">%s%s</div></div>' % (passage(n), SPLITTER, n, spend, blocks)


def reading():
    p = Page('r', READING)
    letters8, letters6 = list('ABCDEFGH'), list('ABCDEF')

    def tf(n, stem, opts):
        return (n, stem, p.choice(n, [(o, '') for o in opts]))

    flow = '<div class="box-title">Building the Windmill</div><ol class="flow">%s</ol>' % ''.join(
        '<li>%s</li>' % s for s in (
            p.fill('William learned some {1} from a library book.', size='w2'),
            p.fill('First, he built a {2} of the windmill.', size='w2'),
            p.fill('Then he collected materials from {3} with a relative.', size='w2'),
            p.fill('He made the windmill blades from pieces of {4}.', size='w2'),
            p.fill('He fixed the blades to a {5} and then to part of a bicycle.', size='w2'),
            'He raised the blades on a tower.'))

    s1 = split(1, block('r-b1', 'Questions 1–5', instr(
        'Complete the flow chart below.', 'Choose <b>NO MORE THAN TWO WORDS</b> from the passage for each answer.') + flow)
        + block('r-b2', 'Questions 6–10', instr('Do the following statements agree with the information given in Reading Passage 1?', 'Write')
                + legend([('TRUE', 'if the statement agrees with the information'),
                          ('FALSE', 'if the statement contradicts the information'),
                          ('NOT GIVEN', 'if there is no information on this')], key=True)
                + qlist([tf(n, s, ('TRUE', 'FALSE', 'NOT GIVEN')) for n, s in (
                    (6, 'William used the electricity he created for village transport.'),
                    (7, 'At first, William’s achievement was ignored by local people.'),
                    (8, 'Journalists from other countries visited William’s farm.'),
                    (9, 'William used money he received to improve water supplies in his village.'),
                    (10, 'The health of the villagers has improved since the windmill was built.'))]))
        + block('r-b3', 'Questions 11–13', instr(
            'Answer the questions below.', 'Use <b>NO MORE THAN ONE WORD and/or a NUMBER</b> from the passage for each answer.')
            + qlist([(n, s, '<div class="ans">%s</div>' % p.text(n, 'w2', number=False)) for n, s in (
                (11, 'How tall was the final tower that William built?'),
                (12, 'What did the villagers use for fuel before the windmill was built?'),
                (13, 'What school subject has become more popular in William’s village?'))])))

    def two(a, b, pair, lead, sentence, options):
        return block('r-' + pair, 'Questions %d–%d' % (a, b), instr(
            'Choose <b>TWO</b> letters, <b>A–E</b>.', lead, sentence) + p.pair(a, b, pair, options))

    s2 = split(2, block('r-b4', 'Questions 14–18', instr(
        'Reading Passage 2 has eight paragraphs, <b>A–H</b>.', 'Which paragraph contains the following information?',
        'You may use any letter more than once.') + qlist([
            (n, s, '<div class="ans">%s</div>' % p.select(n, letters8, number=False)) for n, s in (
                (14, 'a list of the type of people who enjoy going to Chamonix'),
                (15, 'reference to a system that is changing the way visitors reach Chamonix'),
                (16, 'the geographical location of Chamonix'),
                (17, 'mention of the need to control the large tourist population in Chamonix'),
                (18, 'reference to a national environmental target'))]))
        + two(19, 20, 'p19', 'The writer mentions several ways that the authorities aim to educate tourists in Chamonix.',
              'Which <b>TWO</b> of the following ways are mentioned?', [
                  ('A', 'giving instructions about litter'), ('B', 'imposing fines on people who drop litter'),
                  ('C', 'handing out leaflets in the town'), ('D', 'operating a web-based information service'),
                  ('E', 'having a paper-free tourist office')])
        + two(21, 22, 'p21', 'The writer mentions several ways that hotels are reducing their carbon emissions.',
              'Which <b>TWO</b> of the following ways are mentioned?', [
                  ('A', 'using natural cleaning materials'), ('B', 'recycling water'), ('C', 'limiting guest numbers'),
                  ('D', 'providing places for rubbish'), ('E', 'harnessing energy from the sun')])
        + block('r-b5', 'Questions 23–26', instr(
            'Complete the sentences below.', 'Choose <b>NO MORE THAN TWO WORDS</b> from the passage for each answer.') + p.fill('''<div class="notes">
<p>The first people to discover the Chamonix valley were {23}.</p>
<p>Chamonix’s busiest tourist season is the {24}.</p>
<p>Public areas, such as the {25} in Chamonix, are using fewer resources.</p>
<p>The {26} on the mountains around Chamonix provide visual evidence of global warming.</p>
</div>''', size='w2')))

    def mcq(n, stem, *opts):
        return (n, stem, p.choice(n, list(zip('ABCD', opts)), column=True))

    s3 = split(3, block('r-b6', 'Questions 27–31', instr('Choose the correct letter, <b>A</b>, <b>B</b>, <b>C</b> or <b>D</b>.') + qlist([
        mcq(27, 'What does the writer say about dictation?', 'It helped people learn to read.', 'It affected the way people wrote.',
            'It was not used until the 11th century.', 'It was used mainly for correspondence.'),
        mcq(28, 'According to the writer, what changed after the invention of the printing press?',
            'Romance became more popular than serious fiction.', 'Newspapers became more popular than books.',
            'Readers asked for more autobiographies.', 'Authors had a wider choice of topics.'),
        mcq(29, 'In the third paragraph, the writer focuses on the', 'legal concerns of authors.', 'rapid changes in public libraries.',
            'growing status of the written word.', 'recognition of the book as an art form.'),
        mcq(30, 'What does the writer say about screens in the fourth paragraph?', 'They are hard to read.',
            'They are bad for our health.', 'They can improve our work.', 'They can be found everywhere.'),
        mcq(31, 'According to the writer, computers differ from television because they', 'encourage more reading.',
            'attract more criticism.', 'take up more of our leisure time.', 'include more educational content.'),
    ])) + block('r-b7', 'Questions 32–36', instr(
        'Do the following statements agree with the views of the writer in Reading Passage 3?', 'Write')
        + legend([('YES', 'if the statement agrees with the views of the writer'),
                  ('NO', 'if the statement contradicts the views of the writer'),
                  ('NOT GIVEN', 'if it is impossible to say what the writer thinks about this')], key=True)
        + qlist([tf(n, s, ('YES', 'NO', 'NOT GIVEN')) for n, s in (
            (32, 'Screen reading has reduced the number of books and newspapers people read.'),
            (33, 'Screen literacy requires a wider range of visual skills than book-based literacy.'),
            (34, 'Screen reading is more active than book reading.'),
            (35, 'Screens and books produce similar thought patterns in their readers.'),
            (36, 'People are easily persuaded to believe lies on the screen.'))]))
        + block('r-b8', 'Questions 37–40', instr('Complete each sentence with the correct ending, <b>A–F</b>, below.') + legend([
            ('A', 'the accuracy of its information.'), ('B', 'people’s ability to concentrate.'),
            ('C', 'the global use of the Internet.'), ('D', 'how people behave physically when they read screens.'),
            ('E', 'the screen’s ability to make an object seem real.'), ('F', 'how rapidly opinions can be communicated.')])
            + qlist([(n, s, '<div class="ans">%s</div>' % p.select(n, letters6, number=False)) for n, s in (
                (37, 'The film Minority Report illustrates'), (38, 'Our behaviour when we watch a film shows'),
                (39, 'Wikipedia’s success relies on'), (40, 'Webkinz is an example of'))])))

    if sorted(p.used) != sorted(READING):
        die('reading numbers: %r' % sorted(set(READING) ^ set(p.used)))
    return [('p%d' % i, 'Passage %d' % i, section('p%d' % i, 'Reading Passage %d' % i, '', body))
            for i, body in ((1, s1), (2, s2), (3, s3))]


# ---------------------------------------------------------------- Progress test, Units 9-10
def progress():
    key = {
        1: ['First of all'], 2: ['Then'], 3: ['After'], 4: ['Finally'], 5: ['While'],
        6: ['H'], 7: ['G'], 8: ['B'], 9: ['A'], 10: ['E'],
        11: ['cause'], 12: ['make'], 13: ['cause'], 14: ['result'], 15: ['effect'],
        16: ['B'], 17: ['A'], 18: ['B'], 19: ['C'], 20: ['C'],
        21: ['are looking'], 22: ['be seen'], 23: ['built'], 24: ['was used'], 25: ['has been produced'],
        26: ['appearance'], 27: ['surroundings'], 28: ['interior'], 29: ['features'], 30: ['purposes'],
    }
    # ids are numbered 1-5 inside each exercise, as printed.
    used = []

    def cid(ex, k):
        used.append((ex - 1) * 5 + k)
        return 'x%d-%d' % (ex, k), key[(ex - 1) * 5 + k]

    def select(ex, k, options):
        i, ans = cid(ex, k)
        opts = ''.join('<option value="%s">%s</option>' % (attr(o), H.escape(o)) for o in options)
        return ('<span class="q"><b class="qn">%d</b><select class="gap" data-id="%s" data-ans=\'%s\' aria-label="Answer %d">'
                '<option value="">Choose…</option>%s</select><span class="fix" data-for="%s"></span></span>') % (k, i, ans_attr(ans), k, opts, i)

    def choice(ex, k, options, column=False):
        i, ans = cid(ex, k)
        btns = ''.join('<button type="button" class="opt" data-v="%s">%s</button>' % (
            attr(v), ('<b>%s</b>%s' % (H.escape(v), H.escape(t))) if t else H.escape(v)) for v, t in options)
        return ('<div class="opts%s" role="radiogroup" data-id="%s" data-ans=\'%s\' aria-label="Question %d">%s</div>'
                '<span class="fix" data-for="%s"></span>') % (' col' if column else '', i, ans_attr(ans), k, btns, i)

    def box(words, eg):
        return '<div class="box">%s</div>' % ''.join(
            '<span class="w%s">%s</span>' % (' used' if w == eg else '', H.escape(w)) for w in words)

    words1 = ['After', 'As', 'First of all', 'Finally', 'Where', 'At last', 'While', 'Then', 'However']
    pick1 = sorted([w for w in words1 if w != 'Where'], key=str.lower)
    g1 = {k: select(1, k, pick1) for k in range(1, 6)}
    ex1 = box(words1, 'Where') + '''<div class="text"><p>Different types of water pumps are suitable for different locations. <b>0</b> <span class="eg">Where</span> communities have no access to electrical power supplies, a solar water pump is ideal. A solar water pump works by four basic steps. %s, a set of solar panels converts sunlight into electrical flow. %s the electricity flows to a controller, which monitors the water level in the well and storage tank. %s that, the electrical flow powers a pump, which moves water from the well to a storage tank. %s, the water is distributed to water taps in individual homes. %s other pumping systems can be expensive to operate, solar water pumps are relatively easy and cheap to run.</p></div>''' % tuple(g1[k] for k in range(1, 6))

    ends = [('A', 'to store water for when it is needed.'), ('B', 'to help farmers water their crops.'),
            ('C', 'to force water out of the ground.'), ('D', 'to find fresh water underground.'),
            ('E', 'to carry water to people’s houses.'), ('F', 'to make fresh water out of seawater.'),
            ('G', 'to hold back river water.'), ('H', 'to remove waste materials from water.'),
            ('I', 'to get drinking water out of taps.')]
    starts = ['Filters can be used', 'Dams can be constructed', 'Irrigation systems can be set up',
              'Reservoirs can be made', 'Pipes can be installed']
    ex2 = legend(ends) + '<div class="qlist"><div class="qi row"><span><b class="qn">0</b> Desalination plants can be built</span><span class="eg">F</span></div>%s</div>' % ''.join(
        '<div class="qi row"><span><b class="qn">%d</b> %s</span>%s</div>' % (
            k, s, select(2, k, list('ABCDEFGHI')).replace('<b class="qn">%d</b>' % k, ''))
        for k, s in enumerate(starts, 1))

    def pick(k, before, a, b, after):
        return ('<div class="qi"><p class="stem"><b class="qn">%d</b> %s <i>%s / %s</i> %s</p>%s</div>') % (
            k, before, a, b, after, choice(3, k, [(a, ''), (b, '')]))

    ex3 = ('<div class="qlist"><div class="qi"><p class="stem"><b class="qn">0</b> The region has been badly '
           '<span class="eg">affected</span> / <s>resulted</s> by drought this season.</p></div>') + ''.join([
        pick(1, 'Lack of water for farming is the main', 'cause', 'effect', 'of hunger in many of the world’s poorest countries.'),
        pick(2, 'Installing a simple water pump in a village can', 'make', 'cause', 'people’s lives so much easier.'),
        pick(3, 'Poor hygiene facilities can', 'affect', 'cause', 'many serious diseases.'),
        pick(4, 'Millions of people die every year as a', 'result', 'cause', 'of drinking polluted water.'),
        pick(5, 'Having access to clean water has a huge', 'effect', 'result', 'on people’s health.'),
    ]) + '</div>'

    def abc(k, stem, a, b, c):
        return '<div class="qi"><p class="stem"><b class="qn">%d</b> %s</p>%s</div>' % (
            k, stem, choice(4, k, [('A', a), ('B', b), ('C', c)]))

    ex4 = ('<div class="qlist" id="x-abc"><div class="qi"><p class="stem"><b class="qn">0</b> A person can learn to swim at any age.</p>'
           '<div class="abc"><span class="egopt on">A can ✓</span><span class="egopt">B must</span><span class="egopt">C should</span></div></div>') + ''.join([
        abc(1, 'Swimming is a cheap hobby because you ........ buy any special equipment.', 'couldn’t', 'don’t have to', 'mustn’t'),
        abc(2, 'Everyone taking part in the diving course ........ have a health check first.', 'must', 'could', 'might'),
        abc(3, 'You ........ go water-skiing unless you have had proper instruction.', 'don’t have to', 'shouldn’t', 'couldn’t'),
        abc(4, 'I ........ even stand up on my board when I began my windsurfing course.', 'mustn’t', 'shouldn’t', 'couldn’t'),
        abc(5, 'If you train hard, I think you ........ be able to win the sailing competition.', 'have to', 'must', 'might'),
    ]) + '</div>'

    def verb(k, sentence):
        i, ans = cid(5, k)
        gap = ('<input class="gap w3" type="text" autocomplete="off" autocapitalize="off" spellcheck="false" data-id="%s" '
               'data-ans=\'%s\' aria-label="Answer %d"><span class="fix" data-for="%s"></span>') % (i, ans_attr(ans), k, i)
        return '<p><b class="qn">%d</b> %s</p>' % (k, sentence.replace('____', gap))

    ex5 = ('<div class="notes"><p><b class="qn">0</b> The pyramids <span class="eg">were constructed</span> around 4,000 years ago. (construct)</p>'
           + verb(1, 'At the moment, archaeologists ____ for the remains of a prehistoric city in South America. (look)')
           + verb(2, 'Even today, many fine examples of classical Greek architecture can ____ in and around Athens. (see)')
           + verb(3, 'Nearly 2,000 years ago, the Romans ____ a 120-kilometre wall across Britain. (build)')
           + verb(4, 'Historians believe that concrete ____ as a building material in ancient Egypt. (use)')
           + verb(5, 'Some of the best quality marble comes from Carrara in Italy – it ____ there since ancient times. (produce)')
           + '</div>')

    words6 = ['surroundings', 'occupant', 'interior', 'features', 'architect', 'appearance', 'shape', 'purposes', 'block']
    pick6 = sorted([w for w in words6 if w != 'shape'], key=str.lower)
    g6 = {k: select(6, k, pick6) for k in range(1, 6)}
    ex6 = box(words6, 'shape') + '''<div class="text"><p>The Lowry is an arts centre located next to a canal in a former industrial area of Salford, near Manchester, in NW England. It opened in 2000. Because it is situated on a narrow point of land with water on either side, the building is constructed in the <b>0</b> <span class="eg">shape</span> of a triangle. With its smooth, metallic walls and chimney-like tower, The Lowry has an %s like a ship when viewed from the outside. The overall look of the building fits in perfectly with its maritime and industrial %s. This style continues into the %s of the building too, with several %s, such as the blue flooring criss-crossed with silver lines, that reflect the theme of sea travel. The space inside The Lowry is flexible, and can be used for a range of %s such as concerts, exhibitions and conferences.</p></div>''' % tuple(g6[k] for k in range(1, 6))

    if sorted(used) != list(range(1, 31)):
        die('progress test numbers: %r' % sorted(used))
    heads = [
        ('1. Complete the paragraph with a word or phrase from the box. There are three words or phrases which you do not need to use.', ex1),
        ('2. Match the beginnings of the sentences on the left with the endings of sentences on the right. There are three extra endings which you do not need to use.', ex2),
        ('3. Choose the correct word to complete each sentence.', ex3),
        ('4. Choose the best alternative (A, B or C) for each of these sentences.', ex4),
        ('5. Complete these sentences with the correct form (active or passive) and tense of the verb in brackets.', ex5),
        ('6. Complete the paragraph by writing a word from the box in each gap. There are three words which you do not need to use.', ex6),
    ]
    # short headings: they name the exercise in the list of mistakes the teacher gets
    blocks = ''.join(block('x%d' % n, 'Exercise %d' % n, instr(h.split('. ', 1)[1]) + b) for n, (h, b) in enumerate(heads, 1))
    return [('pt', 'Progress test', section('pt', 'Progress Test · Units 9–10', '', blocks))]


# ---------------------------------------------------------------- pages
BOOK = 'Complete IELTS Bands 4-5'
PAGES = [
    dict(file='listening.html', build=listening, key='ih.complete45.practice.listening.v1', testid='complete45-practice-listening',
         title='Complete IELTS 4-5 · Practice Test Listening', h1='Practice Test · Listening',
         cls='listening', meta='40 questions'),
    dict(file='reading.html', build=reading, key='ih.complete45.practice.reading.v1', testid='complete45-practice-reading',
         title='Complete IELTS 4-5 · Practice Test Reading', h1='Practice Test · Reading',
         cls='reading', meta='40 questions · 60 minutes'),
    dict(file='progress-units-9-10.html', build=progress, key='ih.complete45.units910.progress.v1', testid='complete45-units910',
         title='Complete IELTS 4-5 · Units 9-10 Progress Test', h1='Progress Test · Units 9-10',
         cls='progress', meta='30 questions'),
]

HERO_EXTRA = (
    '<div class="result" id="result" hidden role="status">\n'
    '  <h2>You have finished the test</h2>\n'
    '  <p class="big" id="res-score"></p>\n'
    '  <ul id="res-secs"></ul>\n'
    '  <p class="sent" id="res-sent"></p>\n'
    '  <div class="actions" style="border:0;padding-top:0;margin-top:4px">'
    '<button type="button" class="btn primary" id="res-retry" hidden>Send again</button>'
    '<button type="button" class="btn primary" id="res-redo" hidden></button>'
    '<button type="button" class="btn" id="res-show" hidden>Show the correct answers</button>'
    '<button type="button" class="btn" id="res-again">Do the test again</button></div>\n'
    '</div>')
AFTER = (
    '<div class="finish" id="finish">\n'
    '  <button type="button" class="btn primary" id="finish-btn">Finish and send my results</button>\n'
    '</div>')

# ---- the frame around the questions
BACK = ('<a class="topbar-link" href="https://ieltsharper.github.io/portal/" aria-label="Back to the portal" '
        'title="Back to the portal">&larr;</a>')
RANGES = {'listening': ((1, 10), (11, 20), (21, 30), (31, 40)), 'reading': ((1, 13), (14, 26), (27, 40))}


def exam_frame(cfg, secs):
    """Listening and Reading look like the mock tests: toolbar with Submit on top, passages or sections in a bottom bar."""
    top = ('<div class="topbar">\n  %s\n  <span class="brand-mark" aria-hidden="true">IH</span>\n  <h1>Complete IELTS 4-5 · Practice Test</h1>\n</div>\n'
           '<div class="toolbar">\n  <p class="toolbar-title">%s</p>\n  <p class="who" id="who" hidden></p>\n'
           '  <p class="answered"><strong id="answered">0</strong> / 40 answered</p>\n'
           '  <span id="finish"><button type="button" class="btn primary" id="finish-btn">Submit</button></span>\n</div>'
           ) % (BACK, cfg['cls'].capitalize())
    groups = ''
    for (sid, label, _), (a, b) in zip(secs, RANGES[cfg['cls']]):
        chips = ''.join('<button type="button" class="nav-btn" data-nav="%d" aria-label="Question %d">%d</button>' % (n, n, n)
                        for n in range(a, b + 1))
        groups += ('<div class="pg"><div class="pg-seg" aria-hidden="true"><i></i></div><div class="pg-row">'
                   '<button type="button" class="tab pg-label" data-sec="%s" aria-selected="false">%s</button>'
                   '<span class="pg-count"><b>0</b> of %d</span><div class="pg-chips">%s</div></div></div>') % (sid, label, b - a + 1, chips)
    return top, '<footer class="pg-bar" aria-label="Sections and progress">%s</footer>' % groups


def plain_frame(cfg, secs):
    btns = ''.join('<button type="button" class="tab" role="tab" data-sec="%s" aria-selected="false">%s</button>' % (sid, label)
                   for sid, label, _ in secs)
    tabs = '<div class="tabs%s" role="tablist" aria-label="Sections">%s</div>' % (' solo' if len(secs) == 1 else '', btns)
    return ('<div class="topbar">\n  %s\n  <h1>%s</h1>\n  <span class="meta">%s</span>\n%s\n  <p class="who" id="who" hidden></p>\n</div>'
            ) % (BACK, cfg['h1'], cfg['meta'], tabs), ''


# highlight and note tool (the same files as on the other reading pages)
NOTES = ('<link rel="stylesheet" href="ih-annotate.css">\n'
         '<script src="ih-annotate.js" data-roots=".passage, .sec .blk" '
         'data-skip=".fix, .blk-score, .actions, .pairslots, .player" defer></script>')

for cfg in PAGES:
    secs = cfg['build']()
    exam = cfg['cls'] in RANGES
    top, bottom = (exam_frame if exam else plain_frame)(cfg, secs)
    page = TPL
    for k, val in (('@@TITLE@@', cfg['title']), ('@@TOP@@', top), ('@@BOTTOM@@', bottom),
                   ('@@BODY@@', cfg['cls'] + (' exam' if exam else '')), ('@@MODE@@', 'test'), ('@@KEY@@', cfg['key']),
                   ('@@TESTID@@', cfg['testid']), ('@@HERO_EXTRA@@', HERO_EXTRA), ('@@AFTER@@', '' if exam else AFTER),
                   ('@@SECTIONS@@', '\n'.join(s for _, _, s in secs)),
                   ('@@NOTES@@', NOTES if cfg['cls'] in ('reading', 'listening') else '')):
        page = page.replace(k, val)
    if '@@' in page:
        die('unreplaced placeholder in %s: %s' % (cfg['file'], re.findall(r'@@\w+@@', page)[:3]))
    (ROOT / cfg['file']).write_text(page, encoding='utf-8', newline='\n')
    print('wrote', cfg['file'], len(page), 'chars;', len(re.findall(r'data-ans=\'', page)), 'marked answers')

# ---- landing page
style = re.search(r'<style>.*?</style>', TPL, re.S).group(0)
cards = ''.join('<a href="%s"><span class="tag">%s</span><h2>%s</h2><p>%s</p></a>\n' % c for c in (
    ('listening.html', 'Practice test', 'Listening', 'Four sections with recordings, 40 questions.'),
    ('reading.html', 'Practice test', 'Reading', 'Three passages, 40 questions, 60 minutes.'),
    ('progress-units-9-10.html', 'Units 9 and 10', 'Progress Test', 'Six grammar and vocabulary exercises, 30 questions.'),
))
landing = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Complete IELTS 4-5 · Tests · IELTS Harper Portal</title>
%s
<style>.pick{display:grid;gap:14px;margin:0 0 24px}.pick a{display:block;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px 22px;text-decoration:none;color:var(--ink)}.pick a:hover{border-color:var(--brand)}.pick h2{color:var(--heading);font-size:1.25rem;margin:0 0 4px}.pick p{margin:0;color:var(--muted)}.tag{display:inline-block;font-size:.72rem;font-weight:800;letter-spacing:.06em;text-transform:uppercase;border-radius:999px;padding:2px 10px;margin-bottom:8px;background:var(--brand-soft);color:var(--brand)}</style>
</head>
<body>
<div class="topbar">
  <a class="topbar-link" href="https://ieltsharper.github.io/portal/" aria-label="Back to the portal" title="Back to the portal">&larr;</a>
  <h1>%s · Tests</h1>
</div>
<main class="wrap">
  <div class="pick">
%s  </div>
</main>
</body>
</html>
''' % (style, BOOK, cards)
(ROOT / 'index.html').write_text(landing, encoding='utf-8', newline='\n')
print('wrote index.html')
