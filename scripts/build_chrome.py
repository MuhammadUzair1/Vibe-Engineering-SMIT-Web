"""Regenerate the shared site chrome on every page of the Web Guide.

Every page is a standalone HTML file, so the header, sidebar, prev/next pager,
footer and shared script are copied into each one. This script rebuilds all of
them from the single COURSE map below, so adding a class or lesson means:

    1. add the lesson page(s) (copy an existing page as the template),
    2. add them to COURSE below,
    3. run:  python scripts/build_chrome.py

Safe to run repeatedly.
"""
import html
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO_URL = "https://github.com/MuhammadUzair1/Vibe-Engineering-SMIT"
GITHUB_URL = "https://github.com/MuhammadUzair1/"
LINKEDIN_URL = "https://www.linkedin.com/in/muhammaduzairkhan1/"
YEAR = 2026

# (class number, short title for menus, [(file, lesson label), ...])
COURSE = [
    (2, "Orientation & first build", [
        ("class2-welcome.html", "Welcome & first build"),
        ("class2-missing-manual.html", "The Missing Manual"),
        ("class2-eight-stages.html", "Eight stages & cost"),
    ]),
    (3, "How LLMs really work", [
        ("class3-how-llms-work.html", "How LLMs work"),
        ("class3-context-engineering.html", "Context engineering"),
        ("class3-workflows.html", "Workflows & models"),
    ]),
    (4, "Your first real build", [
        ("class4-tooling-setup.html", "Tools & agents.md"),
        ("class4-kanban-build.html", "Build the Kanban app"),
    ]),
    (5, "Git, GitHub & deployment", [
        ("class5-git-basics.html", "Git fundamentals"),
        ("class5-github.html", "GitHub & pull requests"),
        ("class5-vercel.html", "Deploying to Vercel"),
        ("class5-aws.html", "Deploying to AWS"),
        ("class5-recap.html", "Choosing a host & cheat-sheet"),
    ]),
    (6, "Model choice & the YOLO build", [
        ("class6-model-choice.html", "Choosing your model"),
        ("class6-be-the-boss.html", "Be the boss"),
        ("class6-openrouter.html", "Responsible YOLO"),
        ("class6-yolo-build.html", "The YOLO build"),
        ("class6-karpathy-mvp.html", "Karpathy & the MVP"),
    ]),
    (7, "Meet Claude Code", [
        ("class7-rise-of-claude-code.html", "The rise of Claude Code"),
        ("class7-cli-basics.html", "CLI: init, context, testing"),
        ("class7-opencode.html", "OpenCode & free models"),
        ("class7-providers.html", "AMP, OpenRouter & Ollama"),
    ]),
    (8, "Commands & autonomy", [
        ("class8-commands.html", "Commands, shortcuts & config"),
        ("class8-sessions-git.html", "Sessions, checkpoints & Git"),
        ("class8-rewind-yolo.html", "Rewind & YOLO mode"),
        ("class8-ralph-loops.html", "Ralph Loops"),
    ]),
    (9, "MCP, Skills & Plugins", [
        ("class9-big-three.html", "The big three & tools"),
        ("class9-mcp-explained.html", "MCP under the hood"),
        ("class9-adding-mcp.html", "Adding MCP servers"),
        ("class9-skills.html", "Skills — a simpler way"),
        ("class9-skills-marketplaces.html", "Skills marketplaces & Agent Browser"),
        ("class9-plugins.html", "Plugins & your setup"),
    ]),
    (10, "Jira → PR workflow", [
        ("class10-workflow-jira-setup.html", "Workflow & Jira setup"),
        ("class10-jira-mcp.html", "Connecting Jira (MCP)"),
        ("class10-github-mcp.html", "GitHub repo, token & MCP"),
        ("class10-featuredev-plugin.html", "FeatureDev & the 7 stages"),
        ("class10-jira-to-pr.html", "Autonomy: Jira to PR"),
        ("class10-debugging.html", "Debugging strategies"),
    ]),
    (11, "Build a real SaaS", [
        ("class11-saas-setup.html", "The SaaS blueprint"),
        ("class11-claudemd-skills.html", "CLAUDE.md & a custom skill"),
        ("class11-jira-tickets.html", "Planning V1 tickets"),
        ("class11-building-features.html", "Building features"),
        ("class11-testing-cerebras.html", "Testing with Cerebras"),
        ("class11-final-demo.html", "Multi-user, polish & victory"),
    ]),
    (12, "Revision & recap", [
        ("class12-recap-journey.html", "The journey so far"),
        ("class12-foundations.html", "Foundations recap"),
        ("class12-pro-toolkit.html", "The pro toolkit"),
        ("class12-workflow-cheatsheet.html", "Workflow & cheat-sheet"),
    ]),
    (13, "Sub-agents, hooks & plugins", [
        ("class13-controlled-chaos.html", "Controlled chaos"),
        ("class13-finally-project.html", "The FiNALLY project"),
        ("class13-slash-commands.html", "Custom slash commands"),
        ("class13-subagents.html", "Agents & sub-agents"),
        ("class13-hooks.html", "Hooks & events"),
        ("class13-plugins-marketplaces.html", "Plugins & marketplaces"),
    ]),
    (14, "Sandboxing & cloud", [
        ("class14-sandboxing-intro.html", "Sandboxing & why it’s juicy"),
        ("class14-native-sandbox.html", "The native sandbox"),
        ("class14-claude-on-web.html", "Claude Code on the Web"),
        ("class14-sprites.html", "Sprites.dev sandboxes"),
        ("class14-recap-cheatsheet.html", "Recap & cheat-sheet"),
    ]),
    (15, "Big repos & the frontier", [
        ("class15-recap-demo.html", "Recap & the zero-shot demo"),
        ("class15-large-codebases.html", "Large team codebases"),
        ("class15-agent-sdk.html", "The Agent SDK"),
        ("class15-cowork.html", "Claude Cowork"),
        ("class15-openclaw.html", "OpenClaw sidekick"),
    ]),
]
LABS = [
    ("lab1-first-prompt.html", "Lab 1 · One prompt, one app"),
    ("lab2-kanban-agents-md.html", "Lab 2 · agents.md + YOLO"),
]

e = lambda s: html.escape(s, quote=True)

# ---------------------------------------------------------------- lookups
LESSONS = []  # linear reading order: (file, "N.M Label", class number)
for num, _title, pages in COURSE:
    for i, (f, label) in enumerate(pages, 1):
        LESSONS.append((f, f"{num}.{i} {label}", num))
CLASS_OF = {f: n for f, _, n in LESSONS}
LAB_FILES = {f for f, _ in LABS}

# ---------------------------------------------------------------- icons
ICON = {
    "logo": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8.5 7 3.5 12l5 5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/><path d="m15.5 7 5 5-5 5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/><path d="m13.2 4.5-2.4 15" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" opacity=".75"/></svg>',
    "chev": '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="m4 6 4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "moon": '<svg class="i-moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M20.5 14.1A8.5 8.5 0 0 1 9.9 3.5a8.5 8.5 0 1 0 10.6 10.6Z" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round"/></svg>',
    "sun": '<svg class="i-sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="1.9"/><path d="M12 2.5v2.2M12 19.3v2.2M4.6 4.6l1.6 1.6M17.8 17.8l1.6 1.6M2.5 12h2.2M19.3 12h2.2M4.6 19.4l1.6-1.6M17.8 6.2l1.6-1.6" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/></svg>',
    "menu": '<svg class="i-menu" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    "close": '<svg class="i-close" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    "github": '<svg viewBox="0 0 16 16" aria-hidden="true"><path fill="currentColor" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.01 8.01 0 0 0 16 8c0-4.42-3.58-8-8-8Z"/></svg>',
    "linkedin": '<svg viewBox="0 0 16 16" aria-hidden="true"><path fill="currentColor" d="M0 1.15C0 .51.53 0 1.18 0h13.64C15.47 0 16 .51 16 1.15v13.7c0 .64-.53 1.15-1.18 1.15H1.18C.53 16 0 15.49 0 14.85V1.15Zm4.94 12.25V6.17h-2.4v7.23h2.4Zm-1.2-8.22c.84 0 1.36-.55 1.36-1.25-.02-.71-.52-1.25-1.34-1.25-.82 0-1.36.54-1.36 1.25 0 .7.52 1.25 1.33 1.25h.01Zm4.91 8.22V9.36c0-.22.02-.43.08-.59.17-.43.57-.88 1.23-.88.87 0 1.22.66 1.22 1.64v3.87h2.4V9.25c0-2.22-1.18-3.25-2.76-3.25-1.27 0-1.85.7-2.17 1.19v.03h-.01l.01-.03V6.17h-2.4c.03.68 0 7.23 0 7.23h2.4Z"/></svg>',
    "arrow_up": '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 13V3M3.5 7.5 8 3l4.5 4.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>',
}


# ---------------------------------------------------------------- builders
def nav_list(cur):
    """Grouped lesson list used by the desktop sidebar and the mobile drawer."""
    out = ['<div class="grp">Home</div>',
           f'<a class="{"active" if cur == "index.html" else ""}" href="index.html">Course home</a>']
    for num, title, pages in COURSE:
        out.append(f'<div class="grp">Class {num} &middot; {e(title)}</div>')
        for i, (f, label) in enumerate(pages, 1):
            out.append(f'<a class="{"active" if f == cur else ""}" href="{f}">{num}.{i} {e(label)}</a>')
    out.append('<div class="grp">Labs</div>')
    for f, label in LABS:
        out.append(f'<a class="{"active" if f == cur else ""}" href="{f}">{e(label)}</a>')
    return "".join(out)


def header(cur):
    cur_cls = CLASS_OF.get(cur)
    items = []
    for num, title, pages in COURSE:
        on = " on" if num == cur_cls else ""
        items.append(
            f'<a class="dd-item{on}" href="{pages[0][0]}"><span class="n">{num:02d}</span>'
            f'<span class="tx"><b>{e(title)}</b><small>Class {num} &middot; {len(pages)} lessons</small></span></a>')
    total = len(LESSONS)
    act = lambda c: ' class="active"' if c else ""
    return f'''<header class="site-head" id="top">
  <div class="bar">
    <a class="brand" href="index.html" aria-label="Vibe Engineering — course home">
      <span class="glyph">{ICON["logo"]}</span>
      <span class="brand-text"><b>Vibe Engineering</b><small>SMIT &middot; AI Agentic Engineering</small></span>
    </a>
    <nav class="head-nav" aria-label="Primary">
      <a href="index.html"{act(cur == "index.html")}>Home</a>
      <div class="dd" id="dd">
        <button class="dd-btn{" active" if cur_cls else ""}" id="ddBtn" aria-expanded="false" aria-controls="ddPanel">Curriculum {ICON["chev"]}</button>
        <div class="dd-panel" id="ddPanel" role="menu">
          <div class="dd-head"><div><b>Course curriculum</b><span>{len(COURSE)} classes &middot; {total} lessons &middot; {len(LABS)} labs</span></div><a href="index.html#map">View course map &rarr;</a></div>
          <div class="dd-grid">{"".join(items)}</div>
        </div>
      </div>
      <a href="{LABS[0][0]}"{act(cur in LAB_FILES)}>Labs</a>
      <a href="{REPO_URL}" target="_blank" rel="noopener">Resources <span class="ext">&#8599;</span></a>
    </nav>
    <div class="head-actions">
      {f'<span class="here-pill">Class {cur_cls}</span>' if cur_cls else ""}
      <a class="icon-btn gh-btn" href="{REPO_URL}" target="_blank" rel="noopener" aria-label="Course repository on GitHub" title="Course repository on GitHub">{ICON["github"]}</a>
      <button class="icon-btn" id="themeBtn" title="Toggle light / dark" aria-label="Toggle light or dark theme">{ICON["moon"]}{ICON["sun"]}</button>
      <button class="icon-btn menu-btn" id="menuBtn" aria-label="Open menu" aria-expanded="false" aria-controls="mnav">{ICON["menu"]}{ICON["close"]}</button>
    </div>
  </div>
  <div class="prog" aria-hidden="true"><div id="prog"></div></div>
  <div id="mnav" class="mnav">{nav_list(cur)}</div>
</header>'''


def footer():
    half = (len(COURSE) + 1) // 2
    col = lambda rows: "".join(f'<a href="{p[0][0]}"><span>{n:02d}</span>{e(t)}</a>' for n, t, p in rows)
    return f'''<footer class="site-foot">
  <div class="foot-inner">
    <div class="foot-brand">
      <a class="brand" href="index.html"><span class="glyph">{ICON["logo"]}</span><span class="brand-text"><b>Vibe Engineering</b><small>with AI Coding Agents</small></span></a>
      <p>A hands-on course on building and shipping real software with AI coding agents &mdash; taught at SMIT, Saylani Mass IT Training.</p>
      <div class="foot-social">
        <a class="icon-btn" href="{GITHUB_URL}" target="_blank" rel="noopener" aria-label="GitHub">{ICON["github"]}</a>
        <a class="icon-btn" href="{LINKEDIN_URL}" target="_blank" rel="noopener" aria-label="LinkedIn">{ICON["linkedin"]}</a>
      </div>
    </div>
    <div class="foot-col"><h5>Curriculum</h5>{col(COURSE[:half])}</div>
    <div class="foot-col"><h5>&nbsp;</h5>{col(COURSE[half:])}</div>
    <div class="foot-col"><h5>Resources</h5>
      <a href="index.html#map">Course map</a>
      {"".join(f'<a href="{f}">{e(l)}</a>' for f, l in LABS)}
      <a href="{REPO_URL}" target="_blank" rel="noopener">Course repository &#8599;</a>
      <a href="{GITHUB_URL}" target="_blank" rel="noopener">Instructor on GitHub &#8599;</a>
      <a href="{LINKEDIN_URL}" target="_blank" rel="noopener">Instructor on LinkedIn &#8599;</a>
    </div>
  </div>
  <div class="foot-bottom"><div class="foot-bottom-in">
    <span>&copy; {YEAR} Vibe Engineering &middot; SMIT &mdash; Saylani Mass IT Training</span>
    <span>Instructor: <strong>Muhammad Uzair Khan</strong></span>
    <a href="#top" class="totop">Back to top {ICON["arrow_up"]}</a>
  </div></div>
</footer>'''


def pager(cur):
    idx = [f for f, _, _ in LESSONS].index(cur)
    if idx == 0:
        prev = ("index.html", "Course home")
    else:
        prev = LESSONS[idx - 1][:2]
    nxt = LESSONS[idx + 1][:2] if idx + 1 < len(LESSONS) else ("index.html", "Back to course home")
    return (f'<div class="pager"><a href="{prev[0]}"><div class="l">&larr; Previous</div><div class="t">{e(prev[1])}</div></a>'
            f'<a class="nx" href="{nxt[0]}"><div class="l">Next &rarr;</div><div class="t">{e(nxt[1])}</div></a></div>')


THEME_INIT = ('<script id="ve-theme-init">try{var t=localStorage.getItem("ve-theme");'
              'if(t)document.documentElement.setAttribute("data-theme",t)}catch(e){}</script>')

SCRIPT = r'''<script id="ve-chrome">
(function(){
  var root=document.documentElement;
  function setT(t){root.setAttribute('data-theme',t);try{localStorage.setItem('ve-theme',t);}catch(e){}}
  window.__toggleTheme=function(){setT(root.getAttribute('data-theme')==='dark'?'light':'dark');};
  document.addEventListener('DOMContentLoaded',function(){
    var tb=document.getElementById('themeBtn'); if(tb) tb.onclick=window.__toggleTheme;
    // curriculum dropdown
    var dd=document.getElementById('dd'),db=document.getElementById('ddBtn');
    function ddSet(o){if(!dd)return;dd.classList.toggle('open',o);db.setAttribute('aria-expanded',o?'true':'false');}
    if(db){db.onclick=function(ev){ev.stopPropagation();ddSet(!dd.classList.contains('open'));};}
    document.addEventListener('click',function(ev){if(dd&&!dd.contains(ev.target))ddSet(false);});
    // mobile drawer
    var mb=document.getElementById('menuBtn'),mn=document.getElementById('mnav');
    function mSet(o){if(!mn)return;mn.classList.toggle('open',o);mb.classList.toggle('open',o);
      mb.setAttribute('aria-expanded',o?'true':'false');mb.setAttribute('aria-label',o?'Close menu':'Open menu');
      if(o){var a=mn.querySelector('a.active');if(a)a.scrollIntoView({block:'center'});}}
    if(mb){mb.onclick=function(){mSet(!mn.classList.contains('open'));};}
    document.addEventListener('keydown',function(ev){if(ev.key==='Escape'){ddSet(false);mSet(false);}});
    // keep the current lesson visible in the sidebar
    var sa=document.querySelector('aside.side nav a.active');
    if(sa){var sd=sa.closest('aside');if(sd)sd.scrollTop=Math.max(0,sa.offsetTop-sd.clientHeight/3);}
    // scroll reveal
    var els=document.querySelectorAll('.reveal');
    if('IntersectionObserver' in window){
      var io=new IntersectionObserver(function(en){en.forEach(function(x){if(x.isIntersecting){x.target.classList.add('in');io.unobserve(x.target);}});},{threshold:.08});
      els.forEach(function(x){io.observe(x);});
    } else els.forEach(function(x){x.classList.add('in');});
    // active TOC on scroll
    var links=[].slice.call(document.querySelectorAll('.toc a'));
    var heads=links.map(function(a){return document.getElementById(a.getAttribute('href').slice(1));}).filter(Boolean);
    function onScroll(){
      var y=window.scrollY+120,cur=null;
      heads.forEach(function(h){if(h.offsetTop<=y)cur=h.id;});
      links.forEach(function(a){a.classList.toggle('here',a.getAttribute('href')==='#'+cur);});
    }
    window.addEventListener('scroll',onScroll,{passive:true});onScroll();
    // reading progress
    var pb=document.getElementById('prog');
    if(pb){window.addEventListener('scroll',function(){
      var h=document.body.scrollHeight-window.innerHeight;
      pb.style.width=(h>0?(window.scrollY/h*100):0)+'%';
    },{passive:true});}
  });
})();
</script>'''

CSS = r'''/*chrome:start*/
/* ---------- header (generated by scripts/build_chrome.py) ---------- */
.site-head{position:sticky;top:0;z-index:60;border-bottom:1px solid var(--hair);
  background:color-mix(in srgb,var(--bg) 86%,transparent);
  -webkit-backdrop-filter:saturate(1.6) blur(16px);backdrop-filter:saturate(1.6) blur(16px)}
.site-head .bar{position:relative;max-width:var(--maxw);margin:0 auto;height:64px;padding:0 22px;
  display:flex;align-items:center;gap:20px}
.brand{display:flex;align-items:center;gap:11px;color:var(--ink);text-decoration:none!important;white-space:nowrap}
.brand .glyph{width:34px;height:34px;border-radius:10px;display:grid;place-items:center;flex:none;
  background:linear-gradient(140deg,var(--violet-500),var(--violet-800));color:#fff;
  box-shadow:0 6px 14px -6px rgba(109,40,217,.7),inset 0 1px 0 rgba(255,255,255,.25)}
.brand .glyph svg{width:19px;height:19px}
.brand-text{display:flex;flex-direction:column;line-height:1.12}
.brand-text b{font-size:15.5px;font-weight:800;letter-spacing:-.02em;color:var(--ink)}
.brand-text small{font-size:10.5px;font-weight:700;color:var(--muted);letter-spacing:.07em;text-transform:uppercase;margin-top:3px}
.head-nav{margin-left:auto;display:flex;align-items:center;gap:2px}
.head-nav>a,.head-nav .dd-btn{position:relative;display:inline-flex;align-items:center;gap:6px;height:38px;padding:0 13px;
  border:0;border-radius:9px;background:none;font:inherit;font-size:14px;font-weight:620;color:var(--ink-2);
  cursor:pointer;text-decoration:none;transition:background .15s,color .15s}
.head-nav>a.active,.head-nav .dd-btn.active{color:var(--brand);background:none}
.head-nav>a:hover,.head-nav .dd-btn:hover,.dd.open .dd-btn{background:var(--plane);color:var(--ink);text-decoration:none}
.head-nav>a.active:after,.head-nav .dd-btn.active:after{content:"";position:absolute;left:13px;right:13px;bottom:-13px;
  height:2px;border-radius:2px;background:var(--brand)}
.head-nav .ext{font-size:12px;opacity:.6}
.dd-btn svg{width:14px;height:14px;transition:transform .2s}
.dd.open .dd-btn svg{transform:rotate(180deg)}
.dd-panel{position:absolute;top:100%;left:22px;right:22px;margin-top:8px;padding:8px;border-radius:16px;
  background:var(--surface);border:1px solid var(--hair);box-shadow:var(--shadow-lg);
  opacity:0;visibility:hidden;transform:translateY(-6px);transition:opacity .18s,transform .18s,visibility .18s}
.dd.open .dd-panel{opacity:1;visibility:visible;transform:none}
.dd-head{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:12px 14px 14px;
  border-bottom:1px solid var(--hair-2);margin-bottom:6px}
.dd-head b{display:block;font-size:15px;letter-spacing:-.01em}
.dd-head span{font-size:12.5px;color:var(--muted);font-weight:600}
.head-nav .dd-head a{padding:0;background:none;font-size:13.5px;font-weight:700}
.dd-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:2px}
.head-nav .dd-item{display:flex;align-items:center;gap:12px;padding:10px 12px;border-radius:11px;color:var(--ink);text-decoration:none!important}
.head-nav .dd-item:hover{background:var(--plane)}
.dd-item .n{flex:none;width:34px;height:34px;border-radius:9px;display:grid;place-items:center;font-size:12.5px;font-weight:800;
  font-variant-numeric:tabular-nums;background:var(--brand-soft);color:var(--brand-ink)}
.dd-item .tx{display:flex;flex-direction:column;line-height:1.25;min-width:0}
.dd-item b{font-size:14px;font-weight:700;letter-spacing:-.01em}
.dd-item small{font-size:12px;color:var(--muted);font-weight:600}
.head-nav .dd-item.on{background:var(--brand-soft)}
.dd-item.on .n{background:var(--brand);color:#fff}
.head-actions{display:flex;align-items:center;gap:8px;padding-left:16px;border-left:1px solid var(--hair)}
.here-pill{font-size:12px;font-weight:750;letter-spacing:.03em;padding:5px 10px;border-radius:999px;
  background:var(--brand-soft);color:var(--brand-ink);white-space:nowrap}
.icon-btn{width:38px;height:38px;border-radius:10px;border:1px solid var(--hair);background:var(--surface);
  color:var(--ink-2);display:grid;place-items:center;cursor:pointer;transition:border-color .15s,color .15s;padding:0}
.icon-btn:hover{border-color:var(--brand);color:var(--brand);text-decoration:none}
.icon-btn svg{width:18px;height:18px}
.i-sun,.i-close{display:none}
:root[data-theme=dark] .i-sun{display:block}:root[data-theme=dark] .i-moon{display:none}
.menu-btn{display:none}
.menu-btn.open .i-close{display:block}.menu-btn.open .i-menu{display:none}
.prog{position:absolute;left:0;right:0;bottom:-1px;height:2px;pointer-events:none}
#prog{height:2px;width:0;background:linear-gradient(90deg,var(--violet-600),var(--amber-400))}
.mnav{display:none;max-height:calc(100vh - 65px);overflow:auto;padding:6px 22px 28px;border-top:1px solid var(--hair);
  background:var(--bg);font-size:14px}
.mnav.open{display:block}
.mnav .grp{font-size:11px;font-weight:800;letter-spacing:.09em;text-transform:uppercase;color:var(--muted);margin:18px 0 6px}
.mnav a{display:block;padding:8px 12px;border-radius:8px;color:var(--ink-2);font-weight:600}
.mnav a:hover{background:var(--brand-soft);color:var(--brand-ink);text-decoration:none}
.mnav a.active{color:var(--brand);background:var(--brand-soft)}
.side{top:65px;height:calc(100vh - 65px)}
.side .grp{line-height:1.35}
html{scroll-padding-top:80px}
@media(max-width:1040px){.here-pill{display:none}.dd-grid{grid-template-columns:repeat(2,1fr)}}
@media(max-width:900px){
  .head-nav{display:none}.menu-btn{display:grid}
  .head-actions{margin-left:auto;padding-left:0;border-left:0}
}
@media(max-width:460px){.brand-text small{display:none}.gh-btn{display:none}}

/* ---------- footer ---------- */
.footer{display:none}
.site-foot{margin-top:40px;border-top:1px solid var(--hair);background:var(--plane);font-size:14px}
.foot-inner{max-width:var(--maxw);margin:0 auto;padding:52px 22px 40px;display:grid;
  grid-template-columns:1.5fr 1fr 1fr 1fr;gap:40px}
.foot-brand p{color:var(--muted);margin:16px 0 18px;max-width:36ch;line-height:1.6}
.foot-social{display:flex;gap:8px}
.foot-col h5{margin:6px 0 14px;font-size:11.5px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:var(--ink)}
.foot-col a{display:flex;gap:10px;align-items:baseline;padding:5px 0;color:var(--ink-2);font-weight:550}
.foot-col a span{font-size:11.5px;font-weight:800;color:var(--muted);font-variant-numeric:tabular-nums;min-width:18px}
.foot-col a:hover{color:var(--brand);text-decoration:none}
.foot-bottom{border-top:1px solid var(--hair)}
.foot-bottom-in{max-width:var(--maxw);margin:0 auto;padding:18px 22px 22px;display:flex;flex-wrap:wrap;gap:8px 24px;
  align-items:center;justify-content:space-between;color:var(--muted);font-size:13px}
.foot-bottom-in strong{color:var(--ink-2)}
.totop{display:inline-flex;align-items:center;gap:6px;font-weight:700}
.totop svg{width:14px;height:14px}
@media(max-width:900px){.foot-inner{grid-template-columns:1fr 1fr}.foot-brand{grid-column:1/-1}}
@media(max-width:520px){.foot-inner{grid-template-columns:1fr;gap:30px}.foot-col:nth-child(3){margin-top:-30px}.foot-col:nth-child(3) h5{display:none}}

/* ---------- class badges ---------- */
.daybadge.d14{background:#e3e8f0;color:#1f2a3d}
:root[data-theme=dark] .daybadge.d14{background:#1b2230;color:#b8c6dc}
/*chrome:end*/'''


def build(path: pathlib.Path):
    name = path.name
    s = path.read_text(encoding="utf-8")
    orig = s

    # CSS + early theme init
    s = re.sub(r"/\*chrome:start\*/.*?/\*chrome:end\*/\n?", "", s, flags=re.S)
    s = s.replace("</style>", CSS + "\n</style>", 1)
    s = re.sub(r'<script id="ve-theme-init">.*?</script>', "", s, flags=re.S)
    s = s.replace("<style>", THEME_INIT + "<style>", 1)

    s, n = re.subn(r'<header class="site-head".*?</header>', lambda m: header(name), s, count=1, flags=re.S)
    assert n == 1, f"{name}: header not found"
    s, n = re.subn(r'<footer class="(?:footer|site-foot)".*?</footer>', lambda m: footer(), s, count=1, flags=re.S)
    assert n == 1, f"{name}: footer not found"
    s, n = re.subn(r'<script(?: id="ve-chrome")?>(?:(?!<script).)*?</script>(\s*</body>)',
                   lambda m: SCRIPT + m.group(1), s, count=1, flags=re.S)
    assert n == 1, f"{name}: shared script not found"

    if name != "index.html":
        s, n = re.subn(r'(<aside class="side">)<nav>.*?</nav>',
                       lambda m: m.group(1) + "<nav>" + nav_list(name) + "</nav>", s, count=1, flags=re.S)
        assert n == 1, f"{name}: sidebar not found"
    if name in CLASS_OF:
        s, n = re.subn(r'<div class="pager">(?:<a .*?</a>)*</div>', lambda m: pager(name), s, count=1, flags=re.S)
        assert n == 1, f"{name}: pager not found"

    if s != orig:
        path.write_text(s, encoding="utf-8", newline="")
        return True
    return False


def main():
    known = set(CLASS_OF) | LAB_FILES | {"index.html"}
    files = sorted(ROOT.glob("*.html"))
    missing = known - {p.name for p in files}
    assert not missing, f"pages listed in COURSE but missing on disk: {sorted(missing)}"
    stray = [p.name for p in files if p.name not in known]
    if stray:
        print("warning: pages not in COURSE (left out of the menus):", ", ".join(stray))
    changed = sum(build(p) for p in files)
    print(f"chrome rebuilt: {changed} of {len(files)} pages changed")


if __name__ == "__main__":
    main()
