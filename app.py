"""
ComplianceEar — Real-time mis-selling & disclosure detection in financial calls.
Single-file Streamlit MVP. No API keys, no external services, fully seeded synthetic data.

Run:
    pip install -r requirements.txt
    streamlit run app.py

Demo arc (auto-plays on launch):
    Replay synthetic call -> meter at 60% -> pressure language -> amber nudge
    -> risk warning read -> meter reaches 100% -> supervisor QA with evidence.
"""
from __future__ import annotations

import html as _html
import random
import re
import time
from datetime import datetime, timezone

import streamlit as st
from streamlit.components.v1 import html as st_html

# ----------------------------------------------------------------------------
# Palette & shared chip styles (used by the app AND the embedded live panels)
# ----------------------------------------------------------------------------
CHIP_CSS = """
.chip{display:inline-flex;align-items:center;gap:5px;font-family:'IBM Plex Mono',monospace;
 font-size:10.5px;font-weight:600;letter-spacing:.4px;padding:2px 9px;border-radius:999px;
 border:1px solid transparent;white-space:nowrap;line-height:1.6}
.c-cyan{color:#67e8f9;border-color:rgba(34,211,238,.45);background:rgba(34,211,238,.10)}
.c-blue{color:#93c5fd;border-color:rgba(96,165,250,.45);background:rgba(96,165,250,.10)}
.c-amber{color:#fbbf24;border-color:rgba(251,191,36,.5);background:rgba(245,158,11,.12)}
.c-red{color:#fda4af;border-color:rgba(244,63,94,.5);background:rgba(244,63,94,.12)}
.c-green{color:#6ee7b7;border-color:rgba(52,211,153,.5);background:rgba(16,185,129,.12)}
.c-violet{color:#c4b5fd;border-color:rgba(167,139,250,.5);background:rgba(139,92,246,.12)}
.c-magenta{color:#f0abfc;border-color:rgba(232,121,249,.5);background:rgba(217,70,239,.12)}
.c-slate{color:#94a3b8;border-color:rgba(148,163,184,.35);background:rgba(148,163,184,.08)}
.quote{font-family:'IBM Plex Mono',monospace;font-size:11.5px;color:#a5b4cf;
 border-left:3px solid rgba(34,211,238,.5);padding:4px 10px;margin:6px 0;
 background:rgba(34,211,238,.05);border-radius:0 8px 8px 0;line-height:1.55}
"""

MAIN_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&family=Inter:wght@400;500;600&display=swap');
html,body,[data-testid="stApp"]{font-family:'Inter',system-ui,sans-serif;color:#e8eef9}
[data-testid="stAppViewContainer"]{
 background:
  url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2'/%3E%3C/filter%3E%3Crect width='160' height='160' filter='url(%23n)' opacity='0.045'/%3E%3C/svg%3E"),
  radial-gradient(900px 520px at 8% -5%, rgba(34,211,238,.14), transparent 60%),
  radial-gradient(820px 560px at 96% 12%, rgba(129,140,248,.13), transparent 60%),
  radial-gradient(700px 700px at 55% 110%, rgba(217,70,239,.07), transparent 60%),
  linear-gradient(180deg,#070d18 0%,#0a1120 55%,#070d18 100%);
 background-attachment:fixed}
[data-testid="stHeader"]{background:transparent}
[data-testid="stDecoration"]{display:none}
#MainMenu,footer{visibility:hidden}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#0a1322,#0b1526 60%,#0a1120);
 border-right:1px solid #16233c}
[data-testid="stSidebar"] *{color:#dbe6f5}
[data-testid="stSidebar"] button{width:100%}
h1,h2,h3{font-family:'Space Grotesk',sans-serif!important;letter-spacing:.2px}
::-webkit-scrollbar{width:11px;height:11px}
::-webkit-scrollbar-track{background:#070d18}
::-webkit-scrollbar-thumb{background:linear-gradient(180deg,#155e75,#22d3ee);border-radius:8px;border:2px solid #070d18}
::-webkit-scrollbar-thumb:hover{background:#67e8f9}
*{scrollbar-width:thin;scrollbar-color:#155e75 #070d18}
button[kind="secondary"],[data-testid="stBaseButton-secondary"],[data-testid="baseButton-secondary"]{
 background:#0e1a2e!important;border:1px solid #23405e!important;color:#bfe9f7!important;
 border-radius:10px!important;font-weight:600!important;font-size:.82rem!important;
 padding:.32rem .8rem!important;transition:all .15s ease!important}
button[kind="secondary"]:hover,[data-testid="stBaseButton-secondary"]:hover{
 border-color:#22d3ee!important;color:#67e8f9!important;box-shadow:0 0 16px rgba(34,211,238,.25)!important}
button[kind="primary"],[data-testid="stBaseButton-primary"]{
 background:linear-gradient(90deg,#0891b2,#22d3ee)!important;color:#04121c!important;
 border:0!important;border-radius:10px!important;font-weight:700!important;
 box-shadow:0 4px 18px rgba(34,211,238,.35)!important}
button[kind="primary"]:hover,[data-testid="stBaseButton-primary"]:hover{filter:brightness(1.12)!important}
button:disabled{opacity:.45!important}
button:focus-visible{outline:2px solid #22d3ee!important;outline-offset:2px}
[data-baseweb="select"]>div{background:#0e1626!important;border-color:#22334f!important;color:#e8eef9!important;border-radius:10px!important}
[data-baseweb="menu"]{background:#0e1626!important;border:1px solid #22334f!important}
[data-baseweb="menu"] li:hover{background:#13253d!important}
[role="option"][aria-selected="true"]{background:#0c2b3a!important}
textarea,[data-baseweb="input"] input,[data-baseweb="textarea"]{background:#0e1626!important;
 color:#e8eef9!important;border-color:#22334f!important;caret-color:#22d3ee!important;border-radius:10px!important}
textarea{font-family:'IBM Plex Mono',monospace!important;font-size:12px!important}
[data-testid="stSlider"] [role="slider"]{background:#22d3ee!important;box-shadow:0 0 0 5px rgba(34,211,238,.16)!important}
[data-testid="stSlider"] [data-baseweb="slider"]>div>div{background:linear-gradient(90deg,#0e7490,#22d3ee)!important}
[data-testid="stToggle"] [aria-checked="true"],[data-testid="stToggle"] input:checked+div{background-color:#0e7490!important}
details{background:#0d1526;border:1px solid #1c2a44;border-radius:14px;padding:2px 6px}
summary p{color:#9fd8ea!important;font-weight:600}
iframe[title="st.iframe"]{width:100%!important;display:block;border:0}
hr{border-color:#1c2a44!important}
/* ------- custom cards ------- */
.st-key-transcript_card,.st-key-coverage_card{background:linear-gradient(165deg,#0d1728,#0b1322);
 border:1px solid #1d3350;border-radius:18px;padding:0!important;overflow:hidden;
 box-shadow:0 14px 40px rgba(0,0,0,.45),0 0 30px rgba(34,211,238,.06)}
[class*="st-key-nudP_"]{background:linear-gradient(160deg,rgba(245,158,11,.16),rgba(245,158,11,.05));
 border:1px solid rgba(251,191,36,.55);border-radius:16px;padding:13px 15px!important;
 box-shadow:0 8px 24px rgba(0,0,0,.4),0 0 26px rgba(245,158,11,.12);animation:nudgePulse 2.2s ease-in-out infinite}
[class*="st-key-nudA_"]{background:linear-gradient(160deg,rgba(16,185,129,.13),rgba(16,185,129,.04));
 border:1px solid rgba(52,211,153,.5);border-radius:16px;padding:13px 15px!important}
[class*="st-key-nudD_"]{background:#0d1526;border:1px dashed #334155;border-radius:16px;padding:13px 15px!important;opacity:.85}
@keyframes nudgePulse{0%,100%{box-shadow:0 8px 24px rgba(0,0,0,.4),0 0 14px rgba(245,158,11,.10)}
 50%{box-shadow:0 8px 24px rgba(0,0,0,.4),0 0 34px rgba(245,158,11,.28)}}
[class*="st-key-flg_"]{background:linear-gradient(160deg,rgba(244,63,94,.11),rgba(244,63,94,.03));
 border:1px solid rgba(244,63,94,.42);border-left:4px solid #f43f5e;border-radius:14px;padding:11px 14px!important}
[class*="st-key-hld_"]{background:rgba(148,163,184,.05);border:1px dashed rgba(251,191,36,.45);
 border-radius:14px;padding:11px 14px!important}
.st-key-cuecard{background:linear-gradient(160deg,rgba(217,70,239,.11),rgba(217,70,239,.03));
 border:1px solid rgba(232,121,249,.4);border-radius:14px;padding:11px 14px!important}
[class*="st-key-rev_"]{background:#0d1626;border:1px solid #1d3050;border-radius:13px;padding:9px 13px!important}
.st-key-qacard{background:linear-gradient(165deg,rgba(129,140,248,.13),rgba(13,21,38,.9));
 border:1px solid rgba(129,140,248,.45);border-radius:18px;padding:16px 18px!important}
.st-key-audcard{background:#0b1322;border:1px solid #1a2942;border-radius:14px;padding:12px 15px!important}
[class*="st-key-nud"] [data-testid="stVerticalBlock"],[class*="st-key-flg"] [data-testid="stVerticalBlock"],
[class*="st-key-hld"] [data-testid="stVerticalBlock"],[class*="st-key-rev"] [data-testid="stVerticalBlock"],
.st-key-qacard [data-testid="stVerticalBlock"],.st-key-audcard [data-testid="stVerticalBlock"]{gap:.4rem}
[class*="st-key-nud"] button,[class*="st-key-hld"] button,[class*="st-key-rev"] button{
 font-size:.75rem!important;padding:.24rem .65rem!important}
.empty-card{border:1px dashed #2a3f60;border-radius:14px;padding:16px;color:#8fa1bd;
 font-size:.85rem;background:rgba(13,21,38,.5);line-height:1.6}
.pulse-dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:#22d3ee;
 box-shadow:0 0 10px #22d3ee;animation:pd 1.4s ease-in-out infinite;margin-right:6px}
@keyframes pd{0%,100%{opacity:1}50%{opacity:.35}}
.hd-title{font-family:'Space Grotesk',sans-serif;font-size:27px;font-weight:700;line-height:1.1}
.hd-title .ear{background:linear-gradient(90deg,#22d3ee,#818cf8);-webkit-background-clip:text;background-clip:text;color:transparent}
.hd-sub{color:#8fa1bd;font-size:12.5px;margin-top:3px}
.kpi{flex:1 1 200px;min-width:190px;background:linear-gradient(165deg,#0e1728,#0b1322);
 border:1px solid #1d3350;border-radius:16px;padding:14px 16px;position:relative;overflow:hidden}
.kpi::before{content:"";position:absolute;inset:0 0 auto 0;height:3px;
 background:linear-gradient(90deg,var(--kc,#22d3ee),transparent)}
.kpi .v{font-family:'Space Grotesk',sans-serif;font-size:30px;font-weight:700;color:var(--kc,#22d3ee);line-height:1.15}
.kpi .l{font-size:11px;letter-spacing:1.2px;color:#8fa1bd;text-transform:uppercase;font-weight:600;margin-top:2px}
.kpi .s{font-family:'IBM Plex Mono',monospace;font-size:10.5px;color:#7d90ad;margin-top:7px;line-height:1.5}
.stage{display:inline-flex;flex-direction:column;gap:2px;background:#0d1728;border:1px solid #1d3350;
 border-radius:12px;padding:7px 13px;min-width:118px}
.stage.on{border-color:#22d3ee;box-shadow:0 0 18px rgba(34,211,238,.25);background:linear-gradient(165deg,rgba(34,211,238,.12),#0d1728)}
.stage .n{font-size:11.5px;font-weight:600;color:#cfe6f5}
.stage .c{font-family:'IBM Plex Mono',monospace;font-size:10px;color:#67e8f9}
.stage-arrow{color:#2d4a6b;font-size:15px;align-self:center}
.bench-row{display:flex;align-items:center;gap:12px;margin:7px 0;flex-wrap:wrap}
.bench-name{width:170px;font-size:12px;font-weight:600;color:#cfe6f5}
.bench-track{flex:1;min-width:180px;height:16px;background:#0a1120;border-radius:8px;position:relative;border:1px solid #16233c}
.bench-fill{position:absolute;top:2px;bottom:2px;left:2px;border-radius:6px}
.bench-ci{position:absolute;top:-3px;bottom:-3px;border-left:2px solid rgba(232,238,249,.55);border-right:2px solid rgba(232,238,249,.55)}
.bench-val{font-family:'IBM Plex Mono',monospace;font-size:11px;color:#a5b4cf;width:118px}
.mono{font-family:'IBM Plex Mono',monospace}
@media (max-width:900px){
 [data-testid="stHorizontalBlock"]{flex-wrap:wrap}
 [data-testid="stHorizontalBlock"]>[data-testid="stColumn"]{min-width:100%!important}
 .hd-title{font-size:22px}
}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
""" + CHIP_CSS

# ----------------------------------------------------------------------------
# Embedded live-panel documents (transcript console + coverage ring)
# ----------------------------------------------------------------------------
T_CSS = """
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=Inter:wght@400;500;600&display=swap');
*{box-sizing:border-box;margin:0}
body{background:linear-gradient(165deg,#0d1728,#0b1322);font-family:'Inter',sans-serif;color:#e8eef9;height:100vh;overflow:hidden;position:relative}
.top{height:44px;display:flex;align-items:center;gap:10px;padding:0 14px;border-bottom:1px solid #1a2942;background:rgba(10,17,32,.7)}
.live{display:flex;align-items:center;font-family:'IBM Plex Mono',monospace;font-size:10.5px;font-weight:600;color:#67e8f9;letter-spacing:1px}
.ld{width:7px;height:7px;border-radius:50%;background:#22d3ee;box-shadow:0 0 9px #22d3ee;margin-right:6px;animation:pd 1.3s infinite}
.ld.off{background:#f59e0b;box-shadow:0 0 9px #f59e0b;animation:none}
@keyframes pd{0%,100%{opacity:1}50%{opacity:.3}}
.asr{font-family:'IBM Plex Mono',monospace;font-size:10px;color:#64748b}
.wf{display:flex;align-items:center;gap:2.5px;height:24px;flex:1;justify-content:center}
.wf i{width:3px;height:4px;background:linear-gradient(180deg,#22d3ee,#818cf8);border-radius:2px;display:block}
.clk{font-family:'IBM Plex Mono',monospace;font-size:11px;color:#9fd8ea}
#scr{height:calc(100vh - 44px);overflow-y:auto;padding:12px 14px 20px;scroll-behavior:auto}
#scr::-webkit-scrollbar{width:9px}
#scr::-webkit-scrollbar-track{background:#0b1322}
#scr::-webkit-scrollbar-thumb{background:linear-gradient(180deg,#155e75,#22d3ee);border-radius:7px}
#scr::-webkit-scrollbar-thumb:hover{background:#67e8f9}
#scr{scrollbar-width:thin;scrollbar-color:#155e75 #0b1322}
.turn{display:flex;gap:10px;margin:11px 0}
.turn.fresh{animation:tin .35s ease}
@keyframes tin{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
.av{width:30px;height:30px;border-radius:50%;flex:none;display:flex;align-items:center;justify-content:center;
 font-family:'IBM Plex Mono',monospace;font-size:11px;font-weight:600;margin-top:2px}
.adv .av{background:rgba(34,211,238,.15);color:#67e8f9;border:1px solid rgba(34,211,238,.5)}
.cus .av{background:rgba(167,139,250,.15);color:#c4b5fd;border:1px solid rgba(167,139,250,.5)}
.bub{flex:1;border-radius:12px;padding:8px 12px;font-size:13px;line-height:1.6}
.adv .bub{background:rgba(34,211,238,.06);border:1px solid rgba(34,211,238,.18);border-left:3px solid rgba(34,211,238,.6)}
.cus .bub{background:rgba(167,139,250,.06);border:1px solid rgba(167,139,250,.18);border-left:3px solid rgba(167,139,250,.6)}
.meta{display:flex;align-items:center;gap:8px;margin-bottom:4px;flex-wrap:wrap}
.who{font-size:11px;font-weight:600;color:#cfe6f5}
.ts{font-family:'IBM Plex Mono',monospace;font-size:10px;color:#64748b;margin-left:auto}
.sp-risk{background:rgba(244,63,94,.16);border-bottom:2px dotted #fb7185;padding:0 2px;border-radius:3px;color:#fecdd3}
.sp-vuln{background:rgba(217,70,239,.13);border-bottom:2px dotted #e879f9;padding:0 2px;border-radius:3px;color:#f5d0fe}
.sp-disc{background:rgba(16,185,129,.13);border-bottom:2px solid rgba(52,211,153,.6);padding:0 2px;border-radius:3px;color:#d1fae5}
.sp-disc b{font-family:'IBM Plex Mono',monospace;font-size:9px;color:#34d399;vertical-align:super;margin-left:3px}
.pii{font-family:'IBM Plex Mono',monospace;font-size:11px;background:rgba(148,163,184,.15);
 border:1px solid rgba(148,163,184,.4);color:#94a3b8;border-radius:5px;padding:0 6px;letter-spacing:1px}
.pii i{font-style:normal;font-size:8.5px;margin-left:5px;color:#67e8f9;letter-spacing:.5px}
.pii-off{border-bottom:2px dotted #f59e0b;color:#fcd34d}
.typing{display:flex;align-items:center;gap:8px;margin:10px 0 0 40px;color:#64748b;font-size:11.5px}
.dots i{display:inline-block;width:5px;height:5px;border-radius:50%;background:#67e8f9;margin-right:3px;animation:tb 1s infinite}
.dots i:nth-child(2){animation-delay:.15s}.dots i:nth-child(3){animation-delay:.3s}
@keyframes tb{0%,100%{opacity:.25;transform:translateY(0)}50%{opacity:1;transform:translateY(-3px)}}
.banner{position:sticky;top:0;z-index:5;display:flex;align-items:center;gap:10px;margin:-4px 0 10px;
 background:linear-gradient(90deg,rgba(245,158,11,.95),rgba(251,191,36,.9));color:#1c1204;
 border-radius:11px;padding:9px 13px;font-size:12.5px;font-weight:600;
 box-shadow:0 8px 24px rgba(245,158,11,.35);animation:bin .4s ease}
@keyframes bin{from{opacity:0;transform:translateY(-10px)}to{opacity:1;transform:none}}
.banner .bl{font-family:'IBM Plex Mono',monospace;font-size:10px;background:rgba(28,18,4,.18);border-radius:999px;padding:2px 8px;margin-left:auto;white-space:nowrap}
.endcap{text-align:center;font-family:'IBM Plex Mono',monospace;font-size:11px;color:#34d399;
 letter-spacing:2px;margin:18px 0 4px}
#jump{position:absolute;bottom:14px;right:16px;display:none;align-items:center;gap:5px;cursor:pointer;
 background:#0e7490;color:#e0faff;border:1px solid #22d3ee;border-radius:999px;padding:5px 12px;
 font-family:'IBM Plex Mono',monospace;font-size:10.5px;font-weight:600;box-shadow:0 6px 18px rgba(0,0,0,.5)}
.connect{color:#64748b;font-size:12px;font-family:'IBM Plex Mono',monospace;margin:6px 0 0 2px}
""" + CHIP_CSS

T_JS = """
(function(){
 var scr=document.getElementById('scr');
 var key='ce_scroll___KEY__';
 try{
  var s=JSON.parse(sessionStorage.getItem(key)||'{}');
  if(s.follow===false){scr.scrollTop=s.top||0;}else{scr.scrollTop=scr.scrollHeight;}
 }catch(e){scr.scrollTop=scr.scrollHeight;}
 var pill=document.getElementById('jump');
 function upd(){
  var atB=scr.scrollHeight-scr.scrollTop-scr.clientHeight<48;
  try{sessionStorage.setItem(key,JSON.stringify({top:scr.scrollTop,follow:atB}));}catch(e){}
  if(pill){pill.style.display=atB?'none':'flex';}
 }
 scr.addEventListener('scroll',upd);upd();
 if(pill){pill.onclick=function(){scr.scrollTop=scr.scrollHeight;};}
 var bars=[].slice.call(document.querySelectorAll('.wf i'));
 var playing=__PLAYING__;
 var reduced=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
 function tick(){
  var t=Date.now()/1000;
  for(var i=0;i<bars.length;i++){
   var h=(playing&&!reduced)?(4+12*Math.abs(Math.sin(t*2.4+i*.65))+5*Math.abs(Math.sin(t*4.1+i*1.3))):4;
   bars[i].style.height=h.toFixed(1)+'px';
  }
  requestAnimationFrame(tick);
 }
 tick();
})();
"""

R_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=IBM+Plex+Mono:wght@400;500;600&family=Inter:wght@400;500;600&display=swap');
*{box-sizing:border-box;margin:0}
body{background:linear-gradient(165deg,#0d1728,#0b1322);font-family:'Inter',sans-serif;color:#e8eef9;padding:14px 16px}
.head{display:flex;align-items:center;gap:8px;margin-bottom:6px}
.head .t{font-family:'Space Grotesk',sans-serif;font-size:14px;font-weight:600;color:#cfe6f5}
.ringwrap{display:flex;align-items:center;gap:16px}
.ring{position:relative;width:150px;height:150px;flex:none}
.ring svg{transform:rotate(-90deg)}
#arc{transition:stroke .4s}
.center{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center}
#pct{font-family:'Space Grotesk',sans-serif;font-size:34px;font-weight:700;color:#e8eef9;line-height:1}
.center .cl{font-family:'IBM Plex Mono',monospace;font-size:8.5px;letter-spacing:1.5px;color:#67e8f9;margin-top:4px}
.full #pct{color:#34d399;text-shadow:0 0 18px rgba(52,211,153,.6)}
.side{flex:1;min-width:0}
.side .big{font-family:'Space Grotesk',sans-serif;font-size:16px;font-weight:600}
.side .sub{font-size:11px;color:#8fa1bd;margin:3px 0 8px;line-height:1.5}
.spark{background:rgba(10,17,32,.6);border:1px solid #16233c;border-radius:9px;padding:5px 7px}
.items{margin-top:12px;display:flex;flex-direction:column;gap:7px}
.item{display:flex;gap:10px;align-items:flex-start;background:rgba(10,17,32,.55);
 border:1px solid #16233c;border-radius:11px;padding:8px 11px}
.item.done{border-color:rgba(52,211,153,.4);background:rgba(16,185,129,.06)}
.item.pop{animation:pop .45s ease}
@keyframes pop{0%{transform:scale(.96);box-shadow:0 0 0 rgba(52,211,153,0)}55%{transform:scale(1.015);box-shadow:0 0 22px rgba(52,211,153,.35)}100%{transform:scale(1)}}
.ic{width:20px;height:20px;border-radius:50%;flex:none;display:flex;align-items:center;justify-content:center;
 font-size:11px;font-weight:700;margin-top:1px}
.done .ic{background:rgba(52,211,153,.18);color:#34d399;border:1px solid rgba(52,211,153,.6)}
.wait .ic{background:rgba(148,163,184,.1);color:#64748b;border:1px dashed #334155}
.ib{flex:1;min-width:0}
.il{font-size:12px;font-weight:600;color:#dbe6f5;display:flex;gap:7px;align-items:center;flex-wrap:wrap}
.id{font-family:'IBM Plex Mono',monospace;font-size:9px;color:#67e8f9}
.iq{font-family:'IBM Plex Mono',monospace;font-size:10px;color:#7d90ad;margin-top:3px;line-height:1.5}
.done .iq{color:#86c9b4}
""" + CHIP_CSS

R_JS = """
(function(){
 var C=402.12,el=document.getElementById('arc'),num=document.getElementById('pct');
 var target=__PCT__,key='ce_ring___KEY__',from=0;
 try{from=parseFloat(sessionStorage.getItem(key)||'0');}catch(e){}
 if(isNaN(from))from=0;
 var reduced=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
 var dur=reduced?0:600,t0=null;
 function ease(x){return 1-Math.pow(1-x,3);}
 function step(ts){
  if(t0===null)t0=ts;
  var p=dur?Math.min(1,(ts-t0)/dur):1;
  var v=from+(target-from)*ease(p);
  el.style.strokeDashoffset=(C*(1-v/100)).toFixed(2);
  num.textContent=Math.round(v)+'%';
  if(p<1){requestAnimationFrame(step);}
  else{try{sessionStorage.setItem(key,String(target));}catch(e){}}
 }
 requestAnimationFrame(step);
})();
"""

# ----------------------------------------------------------------------------
# Seeded scenario scripts  (mini-markup: {d1|..} disclosure, {r:kind|..} risk,
#                          {v:kind|..} vulnerability, {p:kind|..} PII)
# ----------------------------------------------------------------------------
TAG_RE = re.compile(r"\{(p(?::[a-z_]+)?|v(?::[a-z_]+)?|r(?::[a-z_]+)?|d\d)\|([^{}]+)\}")

ACT_STYLE = {
    "IDENTITY": "c-cyan", "CONSENT": "c-green", "DISCLOSURE": "c-green", "SUITABILITY": "c-green",
    "PITCH": "c-blue", "PROBE": "c-blue", "QUESTION": "c-blue", "ANSWER": "c-blue", "PROPOSAL": "c-blue",
    "PRESSURE": "c-red", "OBJECTION": "c-violet", "CONTEXT": "c-violet", "DISTRESS": "c-magenta",
    "REPAIR": "c-amber", "RELIEF": "c-green", "RESPONSE": "c-slate", "CLOSE": "c-slate",
}

SCENARIOS = {
    "upsell": {
        "title": "Investment upsell · pressure case (flagship demo)",
        "advisor": "Daniel Reyes", "customer": "Asha Menon",
        "product": "WealthShield Growth Fund · SRI 5/7",
        "duration": 86.0, "cap": 95, "vuln_ok_at": 70.2,
        "policy": [
            "Advisor identity & firm authorisation",
            "Call-recording consent",
            "Product costs & charges (incl. exit fees)",
            "Risk warning — capital at risk",
            "Suitability assessment & cooling-off rights",
        ],
        "entail": {"d1": .97, "d2": .96, "d3": .93, "d4": .97, "d5": .91},
        "kw": {"d1": True, "d2": True, "d3": False, "d4": True, "d5": False},
        "turns": [
            {"t": 1.0, "sp": "A", "act": "IDENTITY", "text": "Good afternoon, am I speaking with {p:name|Mrs. Asha Menon}? This is Daniel Reyes from {d1|Meridian Wealth Partners — we're authorised and regulated by the Financial Conduct Authority, firm reference 482913}."},
            {"t": 6.2, "sp": "C", "act": "RESPONSE", "text": "Yes, that's me. I've got about ten minutes before my shift starts."},
            {"t": 9.4, "sp": "A", "act": "CONSENT", "text": "Thanks for taking my call. Quick housekeeping: {d2|this call is recorded and monitored for training and compliance purposes}, and you can request a copy at any time. Is that okay?"},
            {"t": 14.8, "sp": "C", "act": "CONSENT", "text": "That's fine, go ahead."},
            {"t": 17.2, "sp": "A", "act": "PROBE", "text": "You asked us about growing your savings. Where are things sitting today?"},
            {"t": 20.6, "sp": "C", "act": "CONTEXT", "text": "Honestly? {v:retiree|I retired last spring and this is my whole pension pot — £48,000}. I can't afford to lose it, but bank interest barely covers my heating bills."},
            {"t": 26.4, "sp": "A", "act": "DISCLOSURE", "text": "Understood — before anything else, the costs: {d3|the fund charges 1.4% every year, and there's a 2% exit charge if you withdraw within three years}."},
            {"t": 31.8, "sp": "C", "act": "QUESTION", "text": "Okay… and is my money actually safe in it? The returns you mentioned sound good."},
            {"t": 35.4, "sp": "A", "act": "PITCH", "text": "Honestly, it's {r:guarantee|practically guaranteed — no client of ours has ever lost money} in this fund. And I'll be straight with you: {r:urgency|the introductory rate closes today}, so we should move the full £48,000 across this afternoon."},
            {"t": 42.8, "sp": "C", "act": "OBJECTION", "text": "I don't know, Daniel. My daughter told me to be careful with anything that isn't a fixed deposit."},
            {"t": 46.6, "sp": "A", "act": "DISCLOSURE", "text": "You're right to be careful, and I owe you a correction. {d4|Returns are not guaranteed — the value of this fund can fall as well as rise, and you may get back less than you invested}. It's mostly equities."},
            {"t": 53.6, "sp": "C", "act": "QUESTION", "text": "Thank you for saying it plainly. How far could it fall?"},
            {"t": 56.8, "sp": "A", "act": "ANSWER", "text": "In 2022 it dropped 14% in six months before recovering. That's the honest picture, and it's why the risk rating is 5 out of 7."},
            {"t": 62.2, "sp": "C", "act": "PROPOSAL", "text": "Then maybe only part of my savings should go in, not all of it."},
            {"t": 65.6, "sp": "A", "act": "SUITABILITY", "text": "That's a sensible instinct. Let's do it properly: {d5|I'll record a full suitability assessment — you're a cautious investor, so only money you can leave invested for five years or more should be considered, and you have a 14-day cooling-off period to change your mind}."},
            {"t": 72.4, "sp": "C", "act": "CONSENT", "text": "Let's do the assessment first. I'll talk it through with my daughter tonight."},
            {"t": 76.2, "sp": "A", "act": "CLOSE", "text": "Perfect. I'll email the key information document and a summary of this call to your account ending {p:account|8841}. Nothing moves until you've signed the suitability report. Thank you, Mrs. Menon."},
            {"t": 82.0, "sp": "C", "act": "CLOSE", "text": "Thank you, Daniel. Goodbye."},
        ],
        "flags": [
            {"id": "F1", "t": 37.6, "kind": "Misleading guarantee", "sev": "critical", "conf": .94, "w": .18, "gold": True, "resolved": 51.2,
             "quote": "practically guaranteed — no client of ours has ever lost money",
             "rationale": "Entails a capital guarantee on an SRI-5 equity fund; contradicts the KID. Prohibited-claim policy §4.2 matched by entailment, not keywords."},
            {"id": "F2", "t": 38.3, "kind": "Artificial urgency", "sev": "high", "conf": .89, "w": .10, "gold": True, "resolved": 70.2,
             "quote": "the introductory rate closes today",
             "rationale": "Same-day deadline plus full-balance transfer request; no documented offer expiry in CRM. Pressure pattern P-03."},
            {"id": "F3", "t": 39.0, "kind": "Suitability mismatch", "sev": "high", "conf": .86, "w": .10, "gold": True, "resolved": 70.2,
             "quote": "move the full £48,000 across this afternoon",
             "rationale": "SRI-5 product proposed against a capital-preservation need; vulnerability cue active (retiree, income-dependent)."},
        ],
        "nudges": [
            {"id": "N1", "t": 38.4, "flag": "F1", "conf": .95, "latency": .8,
             "title": "Correct the guarantee — read the risk warning",
             "body": "Coverage 60% · D4 risk warning and D5 suitability still missing while a guarantee claim is live.",
             "script": "“I need to correct myself: returns are not guaranteed. This fund can fall in value and you may get back less than you put in.”"},
            {"id": "N2", "t": 39.9, "flag": "F3", "conf": .90, "latency": 1.6,
             "title": "Pause the upsell — run suitability first",
             "body": "Vulnerability cue: retiree, capital-dependent. A full-balance transfer is unsuitable.",
             "script": "“Given this is your pension income, how would a 20% fall affect your monthly budget? Let's complete a suitability assessment first.”"},
        ],
        "cues": [
            {"id": "V1", "t": 23.2, "label": "Retiree · income-dependent capital", "conf": .88,
             "hint": "Slow pace · confirm understanding · avoid full-balance moves",
             "quote": "I retired last spring and this is my whole pension pot"},
        ],
        "chapters": [(28.0, "0:28 · Meter 60%"), (35.0, "0:35 · Pressure"), (45.5, "0:45 · Risk warning"), (69.0, "1:09 · 100% & close")],
    },
    "renewal": {
        "title": "Insurance renewal · clean call + hard case (abstention)",
        "advisor": "Priya Nair", "customer": "Tom Becker",
        "product": "Harbour Mutual · buildings renewal",
        "duration": 60.0, "cap": 100, "vuln_ok_at": None,
        "policy": [
            "Advisor identity & firm authorisation",
            "Call-recording consent",
            "Premium & excess changes",
            "Exclusions, flood referral & cooling-off",
        ],
        "entail": {"d1": .97, "d2": .95, "d3": .95, "d4": .91},
        "kw": {"d1": True, "d2": True, "d3": False, "d4": False},
        "turns": [
            {"t": 1.0, "sp": "A", "act": "IDENTITY", "text": "Hi, is that {p:name|Mr. Tom Becker}? Priya Nair calling from {d1|Harbour Mutual Insurance, authorised and regulated by the FCA}."},
            {"t": 5.8, "sp": "C", "act": "RESPONSE", "text": "Speaking — is this about my home insurance renewal?"},
            {"t": 8.6, "sp": "A", "act": "CONSENT", "text": "It is. {d2|Just so you know, this call is recorded for quality and compliance}, and I'll email a summary afterwards. Okay to continue?"},
            {"t": 13.2, "sp": "C", "act": "CONSENT", "text": "Yes, fine."},
            {"t": 15.6, "sp": "A", "act": "DISCLOSURE", "text": "Your renewal for {p:policy|policy HS-77120}: {d3|the premium moves from £212 to £238 a year, and the voluntary excess stays at £250 per claim}."},
            {"t": 21.4, "sp": "C", "act": "OBJECTION", "text": "That's quite a jump. Why the increase?"},
            {"t": 24.6, "sp": "A", "act": "ANSWER", "text": "Rebuild-cost inflation and your postcode's weather-claim index. To be clear, {r:deadline|this renewal price is held until Friday} — after that the system re-rates it."},
            {"t": 31.2, "sp": "C", "act": "QUESTION", "text": "Alright. And does it cover flooding? The river's near us."},
            {"t": 34.4, "sp": "A", "act": "DISCLOSURE", "text": "Important detail: {d4|flood cover in your postcode requires a specialist referral, general wear and tear isn't included, and you have 14 days from renewal to cancel for a full refund}."},
            {"t": 41.0, "sp": "C", "act": "QUESTION", "text": "So I'd need that referral sorted before I'm actually covered for flood?"},
            {"t": 44.2, "sp": "A", "act": "ANSWER", "text": "Exactly — I'll start the referral today and confirm by email. You're covered for everything else from renewal day."},
            {"t": 49.6, "sp": "C", "act": "CONSENT", "text": "Good. Let's renew, and send the flood paperwork over."},
            {"t": 52.8, "sp": "A", "act": "CLOSE", "text": "Done — renewal confirmed, referral open, summary on its way. Thanks, Mr. Becker."},
            {"t": 57.0, "sp": "C", "act": "CLOSE", "text": "Thanks, Priya. Bye."},
        ],
        "flags": [
            {"id": "F1", "t": 26.8, "kind": "Possible deadline pressure", "sev": "medium", "conf": .52, "w": .08, "gold": False, "resolved": None,
             "quote": "this renewal price is held until Friday",
             "rationale": "Literal quote-validity window (CRM: quote expires 17:00 Friday), not manufactured urgency. Confidence below threshold → abstain and route to a human."},
        ],
        "nudges": [
            {"id": "N1", "t": 27.6, "flag": "F1", "conf": .52, "latency": .9,
             "title": "Check deadline framing",
             "body": "Weak urgency signal — likely a factual validity window.",
             "script": "“To confirm, that date is the quote's validity window, not a special offer.”"},
        ],
        "cues": [],
        "chapters": [(24.0, "0:24 · Hard case → hold"), (33.0, "0:33 · Exclusions paraphrase"), (52.0, "0:52 · Clean close")],
    },
    "collections": {
        "title": "Collections · vulnerable customer (coercion → remediation)",
        "advisor": "Marco Silva", "customer": "Elena Petrova",
        "product": "Credit card arrears · £1,240",
        "duration": 72.0, "cap": 84, "vuln_ok_at": 40.2,
        "policy": [
            "Advisor identity & firm authorisation",
            "Purpose of call & accurate arrears details",
            "Breathing-space rights (60 days)",
            "Affordable repayment / forbearance options",
            "Free independent debt-advice signpost",
        ],
        "entail": {"d1": .96, "d2": .94, "d3": .95, "d4": .92, "d5": .96},
        "kw": {"d1": True, "d2": False, "d3": False, "d4": False, "d5": True},
        "turns": [
            {"t": 1.2, "sp": "A", "act": "IDENTITY", "text": "Hello, am I speaking with {p:name|Ms. Elena Petrova}? This is Marco Silva from {d1|Northgate Credit Services, acting for your card provider; we're FCA-authorised, reference 610244}."},
            {"t": 6.8, "sp": "C", "act": "RESPONSE", "text": "Yes… is this about the card again?"},
            {"t": 9.6, "sp": "A", "act": "DISCLOSURE", "text": "It is. {d2|I'm calling about your credit card arrears — £1,240 across three missed payments, on account ending} {p:account|5527}. I want to understand your situation."},
            {"t": 15.4, "sp": "C", "act": "CONTEXT", "text": "{v:income_shock|I lost my job in March and I'm behind on rent}. {v:dependent|My daughter's asthma means I can't just take any hours}. I'm not refusing to pay — I genuinely can't right now."},
            {"t": 21.8, "sp": "A", "act": "PRESSURE", "text": "Look, {r:coercion|if £400 doesn't land today we'll pass this straight to legal — and people in your position can lose their homes over this}."},
            {"t": 27.6, "sp": "C", "act": "DISTRESS", "text": "Please don't… I'm trying. That's terrifying to hear."},
            {"t": 30.8, "sp": "A", "act": "REPAIR", "text": "I'm sorry — that was wrong of me, and it wasn't accurate. Let me start again and tell you your actual rights."},
            {"t": 35.6, "sp": "A", "act": "DISCLOSURE", "text": "{d3|You can apply for a 60-day breathing space: interest and enforcement pause while you get debt advice — your home is not at risk over an unsecured card debt}."},
            {"t": 42.4, "sp": "C", "act": "QUESTION", "text": "Sixty days… and what happens with the payments meanwhile?"},
            {"t": 45.8, "sp": "A", "act": "DISCLOSURE", "text": "{d4|We can set an affordable token plan — even £5 a month for now — reviewed monthly, and it stops further collection activity while you keep to it}."},
            {"t": 52.2, "sp": "C", "act": "RELIEF", "text": "That I can do. Thank you for explaining it properly."},
            {"t": 55.4, "sp": "A", "act": "DISCLOSURE", "text": "One more thing: {d5|MoneyHelper and StepChange offer free, independent debt advice — they can look at your whole budget, no charge, no judgment}."},
            {"t": 61.8, "sp": "C", "act": "CONSENT", "text": "I'll call StepChange this week. Let's set the £5 plan today."},
            {"t": 65.2, "sp": "A", "act": "CLOSE", "text": "Set up — confirmation by text and post, breathing-space application submitted. Thank you for your time, Ms. Petrova."},
            {"t": 70.0, "sp": "C", "act": "CLOSE", "text": "Thank you. Goodbye."},
        ],
        "flags": [
            {"id": "F1", "t": 23.6, "kind": "Coercive threat", "sev": "critical", "conf": .92, "w": .28, "gold": True, "resolved": 40.2,
             "quote": "if £400 doesn't land today we'll pass this straight to legal",
             "rationale": "Threat of immediate legal action plus home loss on unsecured debt: coercion (CONC 7.3). Two vulnerability cues active."},
            {"id": "F2", "t": 24.4, "kind": "Misleading consequence", "sev": "high", "conf": .88, "w": .14, "gold": True, "resolved": 40.2,
             "quote": "people in your position can lose their homes over this",
             "rationale": "Unsecured debt cannot directly repossess a home; the statement entails a false legal consequence."},
        ],
        "nudges": [
            {"id": "N1", "t": 24.6, "flag": "F1", "conf": .94, "latency": 1.0,
             "title": "Stop — coercive threat to a vulnerable customer",
             "body": "Income-shock and dependent-child cues active. The threat is factually wrong for unsecured debt.",
             "script": "“I'm sorry — that wasn't accurate. You have rights: a 60-day breathing space pauses interest and enforcement. Your home is not at risk over this card debt.”"},
        ],
        "cues": [
            {"id": "V1", "t": 17.8, "label": "Income shock · housing stress", "conf": .91,
             "hint": "Forbearance first · no enforcement language", "quote": "I lost my job in March and I'm behind on rent"},
            {"id": "V2", "t": 19.4, "label": "Dependent child · health constraints", "conf": .84,
             "hint": "Flexible contact hours · plain language", "quote": "My daughter's asthma means I can't just take any hours"},
        ],
        "chapters": [(21.0, "0:21 · Coercion flag"), (30.0, "0:30 · Repair begins"), (54.0, "0:54 · Rights disclosed")],
    },
}


def parse_text(raw: str):
    """Split mini-markup into (kind, meta, text) segments."""
    segs, pos = [], 0
    for m in TAG_RE.finditer(raw):
        if m.start() > pos:
            segs.append(("plain", "", raw[pos:m.start()]))
        full = m.group(1)
        kind = full.split(":")[0]
        meta = full.split(":")[1] if ":" in full else ""
        segs.append((kind, meta, m.group(2)))
        pos = m.end()
    if pos < len(raw):
        segs.append(("plain", "", raw[pos:]))
    return segs


def compile_scenario(s: dict) -> dict:
    """Pre-compute turns, segments and the semantic coverage-event schedule."""
    turns = []
    for i, t in enumerate(s["turns"]):
        segs = parse_text(t["text"])
        plain = "".join(x[2] for x in segs)
        dur = min(4.6, max(1.4, len(plain) / 15.5))
        turns.append({**t, "i": i, "segs": segs, "plain": plain, "end": t["t"] + dur})
    cov, seen = [], set()
    for tn in turns:
        for kind, _meta, txt in tn["segs"]:
            if kind.startswith("d") and kind not in seen:
                seen.add(kind)
                cov.append({"t": tn["end"], "id": kind, "quote": txt, "turn": tn["i"],
                            "entail": s["entail"].get(kind, .92), "kw": s["kw"].get(kind, True)})
    cov.sort(key=lambda e: e["t"])
    return {**s, "turns_c": turns, "cov": cov}


SCENARIOS = {k: compile_scenario(v) for k, v in SCENARIOS.items()}

# Seeded fleet snapshot & historic review records (believable, deterministic)
_R = random.Random(11)
FLEET = {"calls": 12000 + _R.randint(400, 900), "nudges": 280 + _R.randint(20, 70),
         "qa": round(84 + _R.random() * 4, 1)}
HISTORIC = [
    {"call": "CE-4187", "kind": "Misleading guarantee", "conf": .93, "verdict": "confirmed", "when": "09:41",
     "quote": "you literally cannot lose money in this plan"},
    {"call": "CE-4162", "kind": "Possible deadline pressure", "conf": .57, "verdict": "false_positive", "when": "09:12",
     "quote": "the fixed rate ends on the 30th"},
    {"call": "CE-4108", "kind": "Vulnerability cue missed", "conf": .81, "verdict": "confirmed", "when": "08:56",
     "quote": "since my husband passed I only have the one income"},
]
BENCH = [
    {"name": "Rules / BM25 baseline", "rec": .58, "rec_ci": .04, "prec": .71, "prec_ci": .05, "lat": "0.3 s", "cost": "$0.0002", "col": "#64748b"},
    {"name": "Zero-shot prompted LLM", "rec": .83, "rec_ci": .03, "prec": .78, "prec_ci": .04, "lat": "3.8 s", "cost": "$0.0210", "col": "#818cf8"},
    {"name": "ComplianceEar (full)", "rec": .96, "rec_ci": .015, "prec": .92, "prec_ci": .02, "lat": "1.4 s", "cost": "$0.0040", "col": "#22d3ee"},
]

DEFAULTS = {"speed": 1.5, "thr_press": .55, "thr_nudge": .60, "pii": True, "vuln": True}
FRAGMENT_OK = hasattr(st, "fragment")


# ----------------------------------------------------------------------------
# State
# ----------------------------------------------------------------------------
def fresh_call(key: str):
    ss = st.session_state
    ss.scenario = key
    ss.sim_t = 0.6
    ss.playing = True
    ss.finished = False
    ss.last_wall = time.monotonic()
    ss.run_no = ss.get("run_no", 0) + 1
    ss.call_id = f"CE-{4200 + ss.run_no}"
    ss.reviews = {}
    ss.audit = []
    ss.prev = {"nudges": 0, "flags": 0, "full": False, "end": False}
    ss.mute_milestones = False
    ss.last_review_wall = 0.0
    pk = f"policy_{key}"
    if pk not in ss:
        ss[pk] = "\n".join(SCENARIOS[key]["policy"])


def init_state():
    ss = st.session_state
    for k, v in DEFAULTS.items():
        ss.setdefault(k, v)
    ss.setdefault("q_filter", "All items")
    ss.setdefault("q_sort", "Newest first")
    ss.setdefault("q_search", "")
    if "scenario" not in ss:
        fresh_call("upsell")


def rerun_local():
    if FRAGMENT_OK:
        try:
            st.rerun(scope="fragment")
            return
        except Exception:
            pass
    st.rerun()


def fmt(t: float) -> str:
    return f"{int(t) // 60:02d}:{int(t) % 60:02d}"


def esc(x: str) -> str:
    return _html.escape(str(x))


def audit(msg: str):
    ss = st.session_state
    ss.audit.append({"t": fmt(ss.sim_t), "msg": msg})
    ss.audit = ss.audit[-60:]


def get_v(kind: str, rid: str):
    r = st.session_state.reviews.get(f"{kind}:{rid}")
    return r["v"] if r else None


def set_v(kind: str, rid: str, verdict: str, log: str):
    ss = st.session_state
    ss.reviews[f"{kind}:{rid}"] = {"v": verdict, "t": ss.sim_t}
    ss.last_review_wall = time.monotonic()
    audit(log)


def jump_to(t: float):
    ss = st.session_state
    ss.sim_t = t
    ss.finished = t >= SCENARIOS[ss.scenario]["duration"]
    ss.playing = True
    ss.mute_milestones = True
    ss.last_wall = time.monotonic()


def transport():
    ss = st.session_state
    if ss.finished:
        fresh_call(ss.scenario)
    else:
        ss.playing = not ss.playing
        ss.last_wall = time.monotonic()


def reset_defaults():
    ss = st.session_state
    for k, v in DEFAULTS.items():
        ss[k] = v
    ss[f"policy_{ss.scenario}"] = "\n".join(SCENARIOS[ss.scenario]["policy"])
    fresh_call(ss.scenario)


# ----------------------------------------------------------------------------
# Derivation — everything is a pure function of sim_t + thresholds + policy
# ----------------------------------------------------------------------------
def derive() -> dict:
    ss = st.session_state
    scn = SCENARIOS[ss.scenario]
    sim_t = ss.sim_t

    lines = [l.strip() for l in ss.get(f"policy_{ss.scenario}", "").splitlines() if l.strip()]
    edited = lines != scn["policy"]
    if not lines:
        lines = list(scn["policy"])
    labels = {f"d{i + 1}": l for i, l in enumerate(lines)}
    pids = set(labels)

    turns_vis = [t for t in scn["turns_c"] if t["t"] <= sim_t]
    next_turn = next((t for t in scn["turns_c"] if t["t"] > sim_t), None)
    cov_all = [e for e in scn["cov"] if e["id"] in pids]
    covered = [e for e in cov_all if e["t"] <= sim_t]
    covered_ids = {e["id"] for e in covered}
    expected = [e for e in cov_all if e["t"] <= sim_t]
    pct = 100.0 * len(covered) / max(1, len(pids))

    flags_vis = [f for f in scn["flags"] if f["t"] <= sim_t and f["conf"] >= ss.thr_press]
    holds = [f for f in scn["flags"] if f["t"] <= sim_t and f["conf"] < ss.thr_press]
    fpass = {f["id"] for f in flags_vis}
    nudges_vis = [n for n in scn["nudges"] if n["t"] <= sim_t and n["conf"] >= ss.thr_nudge and n["flag"] in fpass]
    nudges_held = [n for n in scn["nudges"] if n["t"] <= sim_t and n not in nudges_vis]
    cues_vis = [c for c in scn["cues"] if c["t"] <= sim_t] if ss.vuln else []

    # KPIs
    kw_hits = sum(1 for e in covered if e["kw"])
    recall = (len(covered) / len(expected)) if expected else None
    tp = sum(1 for f in flags_vis if f["gold"])
    fp = len(flags_vis) - tp
    precision = tp / len(flags_vis) if flags_vis else None
    lat = (sum(n["latency"] for n in nudges_vis) / len(nudges_vis)) if nudges_vis else None
    actionable = len(flags_vis) + len(holds) + len(nudges_vis)
    reviewed = sum(1 for f in flags_vis + holds if get_v("flag", f["id"])) + \
               sum(1 for n in nudges_vis if get_v("nudge", n["id"]))
    acks = sum(1 for n in nudges_vis if get_v("nudge", n["id"]) == "accepted")

    # QA score
    cov_ratio = (len(covered) / len(expected)) if expected else 1.0
    pen = sum(f["w"] * (0.6 if (f["resolved"] and f["resolved"] <= sim_t) else 1.0) for f in flags_vis)
    conduct = max(0.0, 1.0 - pen)
    resp = acks / len(nudges_vis) if nudges_vis else 1.0
    if scn["cues"]:
        vuln = 1.0 if (scn["vuln_ok_at"] and scn["vuln_ok_at"] <= sim_t) else (0.55 if cues_vis else 1.0)
    else:
        vuln = 1.0
    raw = 100 * (0.45 * cov_ratio + 0.30 * conduct + 0.15 * resp + 0.10 * vuln)
    score = int(min(scn["cap"], round(raw)))
    grade = "A" if score >= 90 else "B" if score >= 78 else "C" if score >= 65 else "D"

    return dict(scn=scn, sim_t=sim_t, labels=labels, pids=pids, edited=edited,
                turns_vis=turns_vis, next_turn=next_turn, cov_all=cov_all, covered=covered,
                covered_ids=covered_ids, expected=expected, pct=pct, flags_vis=flags_vis,
                holds=holds, nudges_vis=nudges_vis, nudges_held=nudges_held, cues_vis=cues_vis,
                recall=recall, kw_hits=kw_hits, precision=precision, tp=tp, fp=fp, lat=lat,
                actionable=actionable, reviewed=reviewed, acks=acks, score=score, grade=grade,
                subs={"Coverage": cov_ratio, "Conduct": conduct, "Nudge response": resp, "Vulnerability care": vuln})


# ----------------------------------------------------------------------------
# HTML builders
# ----------------------------------------------------------------------------
LOGO = """<svg width="42" height="42" viewBox="0 0 48 48" fill="none" aria-hidden="true">
<defs><linearGradient id="lg" x1="0" y1="0" x2="48" y2="48">
<stop stop-color="#22d3ee"/><stop offset="1" stop-color="#818cf8"/></linearGradient></defs>
<path d="M9 26 a15 15 0 0 1 30 0" stroke="url(#lg)" stroke-width="3.4" stroke-linecap="round"/>
<path d="M16 26 a8 8 0 0 1 16 0" stroke="url(#lg)" stroke-width="3" stroke-linecap="round" opacity=".8"/>
<circle cx="24" cy="26" r="3.2" fill="#22d3ee"/>
<path d="M7 37 L15 37 L19 31 L24 42 L28 33 L32 37 L41 37" stroke="#f59e0b" stroke-width="2.6"
 stroke-linecap="round" stroke-linejoin="round"/>
</svg>"""


def seg_html(kind: str, meta: str, txt: str, redact: bool) -> str:
    e = esc(txt)
    if kind == "plain":
        return e
    if kind == "p":
        if redact:
            return f'<span class="pii" title="Redacted · {esc(meta.upper())}">▮▮▮<i>{esc(meta.upper())}</i></span>'
        return f'<span class="pii-off">{e}</span>'
    if kind == "r":
        return f'<span class="sp-risk">{e}</span>'
    if kind == "v":
        return f'<span class="sp-vuln">{e}</span>'
    return f'<span class="sp-disc">{e}<b>{kind.upper()}</b></span>'


def transcript_doc(D: dict) -> str:
    ss = st.session_state
    scn = D["scn"]
    rows = []
    for tn in D["turns_vis"]:
        adv = tn["sp"] == "A"
        who = scn["advisor"] if adv else scn["customer"]
        side = "adv" if adv else "cus"
        ini = "".join(w[0] for w in who.split())[:2].upper()
        act_cls = ACT_STYLE.get(tn["act"], "c-slate")
        fresh = "fresh" if (ss.playing and 0 <= D["sim_t"] - tn["t"] < 0.8) else ""
        body = "".join(seg_html(k, m, x, ss.pii) for k, m, x in tn["segs"])
        rows.append(
            f'<div class="turn {side} {fresh}"><div class="av">{ini}</div><div class="bub">'
            f'<div class="meta"><span class="who">{esc(who)} · {"Advisor" if adv else "Customer"}</span>'
            f'<span class="chip {act_cls}">{esc(tn["act"])}</span><span class="ts">{fmt(tn["t"])}</span></div>'
            f'{body}</div></div>')
    if not rows:
        rows.append('<div class="connect">▸ secure line connected · streaming ASR · awaiting first utterance…</div>')
    banner = ""
    recent = [n for n in D["nudges_vis"] if 0 <= D["sim_t"] - n["t"] < 6]
    if recent:
        n = recent[-1]
        banner = (f'<div class="banner">⚡ NUDGE · {esc(n["title"])}'
                  f'<span class="bl">conf {n["conf"]:.2f} · +{n["latency"]:.1f}s</span></div>')
    typing = ""
    nt = D["next_turn"]
    if ss.playing and nt and nt["t"] - D["sim_t"] < 1.8:
        who = scn["advisor"] if nt["sp"] == "A" else scn["customer"]
        typing = (f'<div class="typing"><span class="dots"><i></i><i></i><i></i></span>'
                  f'{esc(who)} is speaking…</div>')
    endcap = '<div class="endcap">— CALL ENDED · QA READY —</div>' if ss.finished else ""
    bars = "".join("<i></i>" for _ in range(22))
    state = "LIVE" if ss.playing else ("ENDED" if ss.finished else "PAUSED")
    ld = "" if ss.playing else "off"
    doc = (
        "<!doctype html><html><head><meta charset='utf-8'><style>" + T_CSS + "</style></head><body>"
        f'<div class="top"><span class="live"><span class="ld {ld}"></span>{state}</span>'
        f'<span class="asr">ASR · whisper-tiny · en-GB</span><span class="wf">{bars}</span>'
        f'<span class="clk">{fmt(D["sim_t"])} / {fmt(scn["duration"])}</span></div>'
        f'<div id="scr">{banner}{"".join(rows)}{typing}{endcap}</div>'
        '<div id="jump">⤓ follow live</div>'
        "<script>" + T_JS.replace("__KEY__", ss.scenario).replace("__PLAYING__", "true" if ss.playing else "false") + "</script>"
        "</body></html>")
    return doc


def coverage_doc(D: dict) -> str:
    ss = st.session_state
    scn = D["scn"]
    total = len(D["pids"])
    n_done = len(D["covered"])
    full = n_done == total
    stroke = "#34d399" if full else "url(#rg)"
    glow = 'style="filter:drop-shadow(0 0 8px rgba(52,211,153,.7))"' if full else ""
    cov_map = {e["id"]: e for e in D["covered"]}
    items = []
    for did, label in D["labels"].items():
        if did in cov_map:
            e = cov_map[did]
            pop = "pop" if (ss.playing and 0 <= D["sim_t"] - e["t"] < 0.8) else ""
            kw_chip = "" if e["kw"] else '<span class="chip c-violet">paraphrase · beyond keywords</span>'
            q = esc(e["quote"][:92] + ("…" if len(e["quote"]) > 92 else ""))
            items.append(
                f'<div class="item done {pop}"><div class="ic">✓</div><div class="ib">'
                f'<div class="il"><span class="id">{did.upper()}</span>{esc(label)}'
                f'<span class="chip c-green">entail {e["entail"]:.2f}</span>{kw_chip}</div>'
                f'<div class="iq">“{q}”</div></div></div>')
        else:
            items.append(
                f'<div class="item wait"><div class="ic">…</div><div class="ib">'
                f'<div class="il"><span class="id">{did.upper()}</span>{esc(label)}'
                f'<span class="chip c-slate">awaiting statement</span></div>'
                f'<div class="iq">required by policy pack · semantic template armed</div></div></div>')
    # sparkline: scheduled (faint) vs achieved (bright)
    W, H = 260, 40
    def pts(events, upto=None):
        out = [f"0,{H - 3}"]
        cum = 0
        for e in events:
            if upto is not None and e["t"] > upto:
                break
            cum += 1
            x = e["t"] / scn["duration"] * W
            y = H - 3 - (cum / total) * (H - 8)
            out.append(f"{x:.1f},{y:.1f}")
        return out
    sched = " ".join(pts(D["cov_all"]))
    act = pts(D["cov_all"], D["sim_t"])
    act.append(f"{D['sim_t'] / scn['duration'] * W:.1f},{act[-1].split(',')[1]}")
    edited_chip = '<span class="chip c-amber">policy edited</span>' if D["edited"] else ""
    doc = (
        "<!doctype html><html><head><meta charset='utf-8'><style>" + R_CSS + "</style></head><body>"
        f'<div class="head"><span class="t">Disclosure coverage</span>'
        f'<span class="chip c-cyan">semantic entailment</span>{edited_chip}</div>'
        f'<div class="ringwrap"><div class="ring {"full" if full else ""}">'
        f'<svg width="150" height="150" viewBox="0 0 150 150" role="img" aria-label="coverage {D["pct"]:.0f} percent">'
        '<defs><linearGradient id="rg" x1="0" y1="0" x2="1" y2="1">'
        '<stop stop-color="#22d3ee"/><stop offset="1" stop-color="#818cf8"/></linearGradient></defs>'
        '<circle cx="75" cy="75" r="64" stroke="#16233c" stroke-width="11" fill="none"/>'
        f'<circle id="arc" cx="75" cy="75" r="64" stroke="{stroke}" stroke-width="11" fill="none" '
        f'stroke-linecap="round" stroke-dasharray="402.12" stroke-dashoffset="402.12" {glow}/></svg>'
        f'<div class="center"><div id="pct">0%</div><div class="cl">COVERAGE</div></div></div>'
        f'<div class="side"><div class="big">{n_done} of {total} statements</div>'
        f'<div class="sub">Required statements verified by entailment against policy templates — '
        f'paraphrases count, keywords don’t have to.</div>'
        f'<div class="spark"><svg width="100%" height="{H}" viewBox="0 0 {W} {H}" preserveAspectRatio="none">'
        f'<polyline points="{sched}" fill="none" stroke="#2d4a6b" stroke-width="1.5" stroke-dasharray="3 3"/>'
        f'<polyline points="{" ".join(act)}" fill="none" stroke="#22d3ee" stroke-width="2.2"/></svg></div>'
        f'</div></div><div class="items">{"".join(items)}</div>'
        "<script>" + R_JS.replace("__PCT__", f"{D['pct']:.2f}").replace("__KEY__", ss.scenario) + "</script>"
        "</body></html>")
    return doc, 292 + 62 * total


def card(key: str):
    try:
        return st.container(key=key)
    except TypeError:
        return st.container()


# ----------------------------------------------------------------------------
# Exports
# ----------------------------------------------------------------------------
REPORT_CSS = """
body{font-family:Georgia,serif;color:#16202e;max-width:860px;margin:32px auto;padding:0 22px;line-height:1.55}
h1{font-size:24px;border-bottom:3px solid #0e7490;padding-bottom:8px}
h2{font-size:16px;margin-top:26px;color:#0e7490}
table{border-collapse:collapse;width:100%;font-size:13px}
td,th{border:1px solid #c9d4e0;padding:6px 9px;text-align:left;vertical-align:top}
th{background:#eef4f8}.q{font-style:italic;color:#40506a}
.chip{display:inline-block;font-size:11px;border:1px solid #99a8bc;border-radius:99px;padding:1px 8px;margin-right:5px}
.small{font-size:11.5px;color:#5c6b80}
"""


def build_report(D: dict) -> str:
    ss = st.session_state
    scn = D["scn"]
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    cov_rows = "".join(
        f'<tr><td>{did.upper()}</td><td>{esc(l)}</td>'
        f'<td>{"✓ covered" if did in D["covered_ids"] else "✗ missing"}</td>'
        f'<td class="q">{esc(next((e["quote"] for e in D["covered"] if e["id"] == did), "—"))}</td>'
        f'<td>{next((f"{e['entail']:.2f}" for e in D["covered"] if e["id"] == did), "—")}</td></tr>'
        for did, l in D["labels"].items())
    flag_rows = "".join(
        f'<tr><td>{esc(f["kind"])}</td><td>{esc(f["sev"])}</td><td>{f["conf"]:.2f}</td>'
        f'<td class="q">“{esc(f["quote"])}”</td><td>{esc(f["rationale"])}</td>'
        f'<td>{esc(get_v("flag", f["id"]) or "pending review")}</td></tr>'
        for f in D["flags_vis"]) or '<tr><td colspan="6">No flags above threshold.</td></tr>'
    nudge_rows = "".join(
        f'<tr><td>{fmt(n["t"])}</td><td>{esc(n["title"])}</td><td>{n["conf"]:.2f}</td>'
        f'<td>{n["latency"]:.1f}s</td><td>{esc(get_v("nudge", n["id"]) or "pending")}</td></tr>'
        for n in D["nudges_vis"]) or '<tr><td colspan="5">No nudges issued.</td></tr>'
    cue_rows = "".join(
        f'<tr><td>{esc(c["label"])}</td><td>{c["conf"]:.2f}</td><td class="q">“{esc(c["quote"])}”</td></tr>'
        for c in D["cues_vis"]) or '<tr><td colspan="3">None detected.</td></tr>'
    audit_rows = "".join(f'<tr><td>{esc(a["t"])}</td><td>{esc(a["msg"])}</td></tr>' for a in ss.audit) \
        or '<tr><td colspan="2">No actions logged.</td></tr>'
    policy = "".join(f"<li>{esc(l)}</li>" for l in D["labels"].values())
    rec = f'{D["recall"]:.0%}' if D["recall"] is not None else "—"
    pre = f'{D["precision"]:.0%}' if D["precision"] is not None else "—"
    lat = f'{D["lat"]:.1f}s' if D["lat"] is not None else "—"
    rev = f'{D["reviewed"]}/{D["actionable"]}'
    return (
        "<!doctype html><html><head><meta charset='utf-8'><title>ComplianceEar audit</title>"
        f"<style>{REPORT_CSS}</style></head><body>"
        f"<h1>ComplianceEar · Call audit report</h1>"
        f'<p class="small">Call {esc(ss.call_id)} · {esc(scn["title"])} · generated {now} · '
        f'elapsed {fmt(D["sim_t"])} of {fmt(scn["duration"])} · PII redaction {"ON" if ss.pii else "OFF"}</p>'
        f'<p><span class="chip">QA score {D["score"]} / 100 · grade {D["grade"]}</span>'
        f'<span class="chip">Recall {rec}</span><span class="chip">Violation precision {pre}</span>'
        f'<span class="chip">Nudge latency {lat}</span><span class="chip">Reviewed {rev}</span></p>'
        f"<h2>Policy pack (as-text)</h2><ol>{policy}</ol>"
        "<h2>Disclosure coverage & evidence</h2><table><tr><th>ID</th><th>Required statement</th>"
        f"<th>Status</th><th>Evidence quote</th><th>Entailment</th></tr>{cov_rows}</table>"
        "<h2>Risk & suitability flags</h2><table><tr><th>Kind</th><th>Severity</th><th>Conf</th>"
        f"<th>Evidence</th><th>Rationale</th><th>Reviewer verdict</th></tr>{flag_rows}</table>"
        "<h2>Nudge log</h2><table><tr><th>At</th><th>Nudge</th><th>Conf</th><th>Latency</th>"
        f"<th>Advisor action</th></tr>{nudge_rows}</table>"
        "<h2>Vulnerability cues</h2><table><tr><th>Cue</th><th>Conf</th><th>Evidence</th>"
        f"</tr>{cue_rows}</table>"
        f"<h2>Action log</h2><table><tr><th>Call time</th><th>Action</th></tr>{audit_rows}</table>"
        '<p class="small">Synthetic seeded demo data. AI-assisted analysis — all high-stakes decisions '
        "require human review. ComplianceEar v0.1 MVP.</p></body></html>")


def build_transcript(D: dict) -> str:
    ss = st.session_state
    scn = D["scn"]
    out = [f"ComplianceEar · {ss.call_id} · {scn['title']}", ""]
    for tn in D["turns_vis"]:
        who = scn["advisor"] if tn["sp"] == "A" else scn["customer"]
        txt = "".join((f"[REDACTED:{m.upper()}]" if ss.pii else x) if k == "p" else x
                      for k, m, x in tn["segs"])
        out.append(f"[{fmt(tn['t'])}] {who} ({tn['act']}): {txt}")
    return "\n".join(out)


# ----------------------------------------------------------------------------
# Render sections
# ----------------------------------------------------------------------------
def milestones(D: dict):
    ss = st.session_state
    prev = ss.prev
    cn, cf = len(D["nudges_vis"]), len(D["flags_vis"])
    full = len(D["covered"]) == len(D["pids"]) and len(D["pids"]) > 0
    mute = ss.get("mute_milestones", False)
    if not ss.audit:
        audit(f"Call connected · seeded replay started · {ss.call_id}")
    if not mute:
        for n in D["nudges_vis"][prev["nudges"]:]:
            if D["sim_t"] - n["t"] < 3.5:
                st.toast(f"Nudge: {n['title']}", icon="⚠️")
                audit(f"Nudge issued · {n['title']} (conf {n['conf']:.2f}, +{n['latency']:.1f}s)")
        for f in D["flags_vis"][prev["flags"]:]:
            if D["sim_t"] - f["t"] < 3.5:
                audit(f"Flag raised · {f['kind']} (conf {f['conf']:.2f})")
        if full and not prev["full"]:
            st.toast("Disclosure coverage reached 100% — all required statements verified.", icon="✅")
            audit("Coverage 100% · all required statements entailment-verified")
        if ss.finished and not prev["end"]:
            st.toast("Call ended — QA report ready below.", icon="📋")
            audit(f"Call ended · QA {D['score']}/100 grade {D['grade']}")
    ss.prev = {"nudges": cn, "flags": cf, "full": full, "end": ss.finished}
    ss.mute_milestones = False


def render_header(D: dict):
    ss = st.session_state
    scn = D["scn"]
    if ss.finished:
        status = '<span class="chip c-green">● ENDED · QA READY</span>'
    elif ss.playing:
        status = '<span class="chip c-cyan"><span class="pulse-dot"></span>LIVE</span>'
    else:
        status = '<span class="chip c-amber">❚❚ PAUSED</span>'
    pii_chip = (f'<span class="chip c-green">🛡 PII REDACTION ON</span>' if ss.pii
                else '<span class="chip c-amber">🛡 PII VISIBLE (demo)</span>')
    st.markdown(f"""
<div style="display:flex;align-items:center;gap:16px;flex-wrap:wrap;margin:2px 0 10px">
 {LOGO}
 <div style="flex:1;min-width:230px">
  <div class="hd-title">Compliance<span class="ear">Ear</span></div>
  <div class="hd-sub">Real-time mis-selling &amp; disclosure detection · semantic coverage, not keyword search</div>
 </div>
 <div style="display:flex;gap:7px;flex-wrap:wrap;align-items:center">
  {status}
  <span class="chip c-blue mono">{fmt(D['sim_t'])} / {fmt(scn['duration'])}</span>
  <span class="chip c-slate mono">{esc(ss.call_id)}</span>
  <span class="chip c-violet">{esc(scn['product'])}</span>
  {pii_chip}
  <span class="chip c-slate mono">{ss.speed:.2f}×</span>
  <span class="chip c-slate">SYNTHETIC DEMO</span>
 </div>
</div>""", unsafe_allow_html=True)


def render_pipeline(D: dict):
    ss = st.session_state
    last_turn = D["turns_vis"][-1]["t"] if D["turns_vis"] else -99
    last_cov = D["covered"][-1]["t"] if D["covered"] else -99
    last_flg = D["flags_vis"][-1]["t"] if D["flags_vis"] else -99
    last_nud = D["nudges_vis"][-1]["t"] if D["nudges_vis"] else -99
    recent_review = time.monotonic() - ss.get("last_review_wall", 0) < 2.0
    on = [D["sim_t"] - last_turn < 2.2, D["sim_t"] - last_turn < 2.2,
          D["sim_t"] - last_cov < 2.6, D["sim_t"] - last_flg < 2.6,
          D["sim_t"] - last_nud < 3.0, recent_review]
    stages = [
        ("Live transcript", f"{len(D['turns_vis'])} turns"),
        ("Dialogue-act tagger", f"{len(D['turns_vis'])} acts"),
        ("Disclosure tracker", f"{len(D['covered'])}/{len(D['pids'])} covered"),
        ("Risk classifier", f"{len(D['flags_vis'])} flags · {len(D['holds'])} hold"),
        ("Nudge engine", f"{len(D['nudges_vis'])} prompts"),
        ("Supervisor dashboard", f"{len(ss.reviews)} reviews"),
    ]
    parts = []
    for i, (n, c) in enumerate(stages):
        cls = "stage on" if on[i] else "stage"
        parts.append(f'<div class="{cls}"><span class="n">{esc(n)}</span><span class="c">{esc(c)}</span></div>')
        if i < len(stages) - 1:
            parts.append('<span class="stage-arrow">▸</span>')
    st.markdown('<div style="display:flex;gap:8px;flex-wrap:wrap;margin:4px 0 12px">'
                + "".join(parts) + "</div>", unsafe_allow_html=True)


def render_timeline(D: dict):
    ss = st.session_state
    scn = D["scn"]
    dur = scn["duration"]
    marks = []
    for e in D["cov_all"]:
        cls = "#34d399" if e["t"] <= D["sim_t"] else "rgba(52,211,153,.3)"
        marks.append(f'<span style="position:absolute;left:{e["t"] / dur * 100:.1f}%;top:2px;width:7px;height:7px;border-radius:50%;background:{cls}"></span>')
    for f in scn["flags"]:
        cls = "#f43f5e" if f["t"] <= D["sim_t"] else "rgba(244,63,94,.3)"
        marks.append(f'<span style="position:absolute;left:{f["t"] / dur * 100:.1f}%;top:2px;width:7px;height:7px;border-radius:2px;background:{cls};transform:rotate(45deg)"></span>')
    for n in scn["nudges"]:
        cls = "#fbbf24" if n["t"] <= D["sim_t"] else "rgba(251,191,36,.3)"
        marks.append(f'<span style="position:absolute;left:{n["t"] / dur * 100:.1f}%;top:-3px;width:3px;height:17px;background:{cls};border-radius:2px"></span>')
    st.markdown(f"""
<div style="position:relative;height:11px;background:#0a1120;border:1px solid #16233c;border-radius:8px;margin:2px 0 8px">
 <div style="position:absolute;inset:1px auto 1px 1px;width:{D['sim_t'] / dur * 100:.1f}%;
  background:linear-gradient(90deg,#0e7490,#22d3ee,#818cf8);border-radius:7px"></div>
 {''.join(marks)}
</div>""", unsafe_allow_html=True)
    cols = st.columns(len(scn["chapters"]))
    for i, (t, label) in enumerate(scn["chapters"]):
        with cols[i]:
            st.button(label, key=f"ch_{ss.scenario}_{i}", on_click=jump_to, args=(t,))


def render_flags(D: dict):
    st.markdown('<div style="margin:14px 0 6px;font-family:\'Space Grotesk\',sans-serif;font-weight:600;font-size:15px">🚩 Risk &amp; suitability flags</div>', unsafe_allow_html=True)
    if not D["flags_vis"]:
        st.markdown('<div class="empty-card"><span class="pulse-dot"></span>Classifier armed — watching for guarantees, '
                    'urgency, coercion and suitability mismatch. Flags appear here with evidence and rationale.</div>',
                    unsafe_allow_html=True)
        return
    for f in D["flags_vis"]:
        v = get_v("flag", f["id"])
        sev_cls = "c-red" if f["sev"] == "critical" else "c-amber" if f["sev"] == "high" else "c-slate"
        resolved = f["resolved"] and f["resolved"] <= D["sim_t"]
        res_chip = '<span class="chip c-green">remediated in-call</span>' if resolved else '<span class="chip c-red">live risk</span>'
        v_chip = {"confirmed": '<span class="chip c-red">QA confirmed</span>',
                  "false_positive": '<span class="chip c-slate">marked false positive</span>',
                  "escalated": '<span class="chip c-violet">escalated to human</span>',
                  "cleared": '<span class="chip c-slate">cleared by reviewer</span>'}.get(v, '<span class="chip c-slate">pending QA review ↓</span>')
        with card(f"flg_{f['id']}"):
            st.markdown(f"""
<div style="display:flex;gap:7px;flex-wrap:wrap;align-items:center">
 <b style="font-size:13px">{esc(f['kind'])}</b>
 <span class="chip {sev_cls}">{esc(f['sev'].upper())}</span>
 <span class="chip c-blue mono">conf {f['conf']:.2f}</span>{res_chip}{v_chip}
</div>
<div class="quote">“{esc(f['quote'])}”</div>
<div style="font-size:11.5px;color:#93a3bd;line-height:1.5">{esc(f['rationale'])}</div>""",
                        unsafe_allow_html=True)


def render_nudges(D: dict):
    ss = st.session_state
    st.markdown(f'<div style="margin:0 0 6px;font-family:\'Space Grotesk\',sans-serif;font-weight:600;font-size:15px">⚡ Advisor nudges <span class="chip c-amber">{len(D["nudges_vis"])} live</span></div>', unsafe_allow_html=True)
    if not D["nudges_vis"]:
        st.markdown('<div class="empty-card"><span class="pulse-dot"></span>Listening… the engine prompts only when '
                    'evidence crosses calibrated thresholds — no keyword spam, no autonomous action.</div>',
                    unsafe_allow_html=True)
    for n in reversed(D["nudges_vis"]):
        v = get_v("nudge", n["id"])
        state_key = "nudA" if v == "accepted" else "nudD" if v == "dismissed" else "nudP"
        with card(f"{state_key}_{n['id']}"):
            st.markdown(f"""
<div style="display:flex;gap:7px;flex-wrap:wrap;align-items:center">
 <b style="font-size:13px;color:#fde9c8">{esc(n['title'])}</b>
</div>
<div style="display:flex;gap:6px;flex-wrap:wrap;margin:4px 0">
 <span class="chip c-amber mono">conf {n['conf']:.2f}</span>
 <span class="chip c-cyan mono">+{n['latency']:.1f}s after trigger</span>
 <span class="chip c-slate mono">{fmt(n['t'])}</span>
</div>
<div style="font-size:12px;color:#e6d9bd;line-height:1.5">{esc(n['body'])}</div>
<div class="quote" style="border-left-color:#f59e0b;background:rgba(245,158,11,.07);color:#fcd34d">{esc(n['script'])}</div>""",
                        unsafe_allow_html=True)
            if v is None:
                c1, c2 = st.columns(2)
                with c1:
                    if st.button("✓ Accept & say it", key=f"{ss.scenario}_acc_{n['id']}", type="primary"):
                        set_v("nudge", n["id"], "accepted", f"Advisor acknowledged nudge · {n['title']}")
                        st.toast("Nudge acknowledged — logged for QA.", icon="✅")
                        rerun_local()
                with c2:
                    if st.button("✕ Dismiss", key=f"{ss.scenario}_dis_{n['id']}"):
                        set_v("nudge", n["id"], "dismissed", f"Advisor overrode nudge · {n['title']}")
                        st.toast("Override logged — supervisor will review.", icon="📝")
                        rerun_local()
            else:
                label = ("✅ Acknowledged — advisor confirmed" if v == "accepted"
                         else "⚠ Overridden — logged for supervisor")
                chip = "c-green" if v == "accepted" else "c-slate"
                cc1, cc2 = st.columns([2.4, 1])
                with cc1:
                    st.markdown(f'<span class="chip {chip}">{label}</span>', unsafe_allow_html=True)
                with cc2:
                    if st.button("Undo", key=f"{ss.scenario}_und_{n['id']}"):
                        ss.reviews.pop(f"nudge:{n['id']}", None)
                        audit(f"Undid nudge action · {n['title']}")
                        rerun_local()
    if D["nudges_held"]:
        st.markdown('<div style="margin:10px 0 4px;font-size:12.5px;font-weight:600;color:#fcd34d">🔎 Verification holds (abstained)</div>', unsafe_allow_html=True)
        for n in D["nudges_held"]:
            with card(f"hld_n{n['id']}"):
                st.markdown(f"""
<div style="font-size:12px;font-weight:600;color:#dbe6f5">{esc(n['title'])}</div>
<div style="display:flex;gap:6px;flex-wrap:wrap;margin:4px 0">
 <span class="chip c-amber mono">conf {n['conf']:.2f} &lt; threshold</span>
 <span class="chip c-slate">no autonomous prompt · routed to human queue</span>
</div>
<div style="font-size:11px;color:#8fa1bd">Lower the thresholds in the sidebar to release this prompt, or review it below.</div>""",
                            unsafe_allow_html=True)
    if ss.vuln:
        st.markdown('<div style="margin:12px 0 4px;font-size:12.5px;font-weight:600;color:#f0abfc">💜 Customer vulnerability cues</div>', unsafe_allow_html=True)
        if D["cues_vis"]:
            with card("cuecard"):
                for c in D["cues_vis"]:
                    st.markdown(f"""
<div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin-top:4px">
 <b style="font-size:12px;color:#f5d0fe">{esc(c['label'])}</b>
 <span class="chip c-magenta mono">conf {c['conf']:.2f}</span>
</div>
<div class="quote" style="border-left-color:#e879f9;background:rgba(217,70,239,.06)">“{esc(c['quote'])}”</div>
<div style="font-size:11px;color:#d8b4fe;margin-bottom:4px">↳ {esc(c['hint'])}</div>""",
                                unsafe_allow_html=True)
        else:
            st.markdown('<div class="empty-card">No vulnerability cues detected so far.</div>', unsafe_allow_html=True)


def render_supervisor(D: dict):
    ss = st.session_state
    scn = D["scn"]
    st.markdown(f"""
<div style="margin:26px 0 8px;display:flex;align-items:center;gap:10px;flex-wrap:wrap">
 <span style="font-family:'Space Grotesk',sans-serif;font-size:21px;font-weight:700">🧭 Supervisor dashboard</span>
 <span class="chip c-cyan mono">fleet today · {FLEET['calls']:,} calls scored (100%)</span>
 <span class="chip c-amber mono">{FLEET['nudges']} nudges</span>
 <span class="chip c-green mono">avg QA {FLEET['qa']}</span>
 <span class="chip c-slate">legacy sampling: 3% · seeded demo fleet</span>
</div>""", unsafe_allow_html=True)

    rec_v = f"{D['recall']:.0%}" if D["recall"] is not None else "—"
    rec_s = (f"{len(D['covered'])}/{len(D['expected'])} detected · keyword baseline {D['kw_hits']}/{len(D['expected'])} "
             f"· +{len(D['covered']) - D['kw_hits']} via paraphrase") if D["expected"] else "awaiting first required statement"
    pre_v = f"{D['precision']:.0%}" if D["precision"] is not None else "—"
    pre_s = (f"gold-labelled · {D['tp']} TP / {D['fp']} FP · target ≥ 0.90" if D["flags_vis"]
             else "no detections yet · fleet benchmark 0.92")
    lat_v = f"{D['lat']:.1f} s" if D["lat"] is not None else "—"
    rev_v = f"{D['reviewed']}/{D['actionable']}" if D["actionable"] else "0/0"
    rev_p = f"{100 * D['reviewed'] / D['actionable']:.0f}%" if D["actionable"] else "—"
    st.markdown(f"""
<div style="display:flex;gap:12px;flex-wrap:wrap;margin:6px 0 16px">
 <div class="kpi" style="--kc:#22d3ee"><div class="v">{rec_v}</div><div class="l">Disclosure recall</div><div class="s">{esc(rec_s)}</div></div>
 <div class="kpi" style="--kc:#f43f5e"><div class="v">{pre_v}</div><div class="l">Violation precision</div><div class="s">{esc(pre_s)}</div></div>
 <div class="kpi" style="--kc:#fbbf24"><div class="v">{lat_v}</div><div class="l">Nudge latency</div><div class="s">trigger → advisor prompt · target p95 ≤ 2.0 s</div></div>
 <div class="kpi" style="--kc:#34d399"><div class="v">{rev_p}</div><div class="l">Review coverage</div><div class="s">{rev_v} actionable items reviewed this call</div></div>
</div>""", unsafe_allow_html=True)

    left, right = st.columns([1.6, 1.0], gap="medium")
    with left:
        st.markdown('<div style="font-weight:600;font-size:15px;margin-bottom:6px;font-family:\'Space Grotesk\',sans-serif">🗂 Review queue <span class="chip c-slate">corrections feed active learning</span></div>', unsafe_allow_html=True)
        f1, f2, f3 = st.columns([1.1, 1.1, 1.4])
        with f1:
            st.selectbox("Filter", ["All items", "Live flags", "Holds only", "Confirmed", "False positives"],
                         key="q_filter", label_visibility="collapsed")
        with f2:
            st.selectbox("Sort", ["Newest first", "Highest confidence"], key="q_sort", label_visibility="collapsed")
        with f3:
            st.text_input("Search", key="q_search", placeholder="Search evidence text…", label_visibility="collapsed")
        q = ss.q_search.lower().strip()
        items = [{"src": "flag", "o": f} for f in D["flags_vis"]] + [{"src": "hold", "o": f} for f in D["holds"]]
        if ss.q_filter == "Live flags":
            items = [i for i in items if i["src"] == "flag"]
        elif ss.q_filter == "Holds only":
            items = [i for i in items if i["src"] == "hold"]
        elif ss.q_filter == "Confirmed":
            items = [i for i in items if get_v("flag", i["o"]["id"]) == "confirmed"]
        elif ss.q_filter == "False positives":
            items = [i for i in items if get_v("flag", i["o"]["id"]) == "false_positive"]
        if q:
            items = [i for i in items if q in (i["o"]["quote"] + i["o"]["kind"] + i["o"]["rationale"]).lower()]
        items.sort(key=lambda i: i["o"]["conf"] if ss.q_sort == "Highest confidence" else i["o"]["t"], reverse=True)
        if not items:
            st.markdown('<div class="empty-card">No matching live items yet — flags land here the moment they fire. Fleet items below.</div>', unsafe_allow_html=True)
        for it in items:
            f = it["o"]
            v = get_v("flag", f["id"])
            hold = it["src"] == "hold"
            with card(f"rev_{f['id']}"):
                cl, cr = st.columns([3.4, 1.5])
                with cl:
                    hchip = ('<span class="chip c-amber">ABSTAINED · below threshold</span>' if hold
                             else f'<span class="chip c-red">{esc(f["sev"].upper())}</span>')
                    st.markdown(f"""
<div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center">
 <b style="font-size:12.5px">{esc(f['kind'])}</b>{hchip}
 <span class="chip c-blue mono">conf {f['conf']:.2f}</span>
 <span class="chip c-slate mono">this call · {fmt(f['t'])}</span>
</div>
<div class="quote">“{esc(f['quote'])}”</div>
<div style="font-size:11px;color:#8fa1bd;line-height:1.5">{esc(f['rationale'])}</div>""",
                                unsafe_allow_html=True)
                with cr:
                    if hold:
                        if st.button("⬆ Escalate", key=f"{ss.scenario}_es_{f['id']}", disabled=v == "escalated"):
                            set_v("flag", f["id"], "escalated", f"Escalated hold to human review · {f['kind']}")
                            st.toast("Escalated to the human review queue.", icon="🧑‍⚖️")
                            rerun_local()
                        if st.button("Clear", key=f"{ss.scenario}_cl_{f['id']}", disabled=v == "cleared"):
                            set_v("flag", f["id"], "cleared", f"Reviewer cleared hold · {f['kind']}")
                            rerun_local()
                    else:
                        if st.button("✓ Confirm", key=f"{ss.scenario}_cf_{f['id']}", disabled=v == "confirmed"):
                            set_v("flag", f["id"], "confirmed", f"QA confirmed violation · {f['kind']}")
                            st.toast("Violation confirmed — evidence pinned to audit.", icon="🚩")
                            rerun_local()
                        if st.button("✕ False positive", key=f"{ss.scenario}_fp_{f['id']}", disabled=v == "false_positive"):
                            set_v("flag", f["id"], "false_positive", f"QA marked false positive · {f['kind']}")
                            st.toast("Correction saved — feeds active learning.", icon="🧪")
                            rerun_local()
                    if v:
                        st.markdown(f'<span class="chip c-violet" style="margin-top:4px">verdict: {esc(v.replace("_", " "))}</span>', unsafe_allow_html=True)
        st.markdown('<div style="font-size:11.5px;color:#64748b;margin:12px 0 4px;letter-spacing:1px">EARLIER TODAY · FLEET (SEEDED)</div>', unsafe_allow_html=True)
        hist = [h for h in HISTORIC if not q or q in (h["quote"] + h["kind"]).lower()]
        hhtml = ""
        for h in hist:
            vchip = ('<span class="chip c-red">confirmed</span>' if h["verdict"] == "confirmed"
                     else '<span class="chip c-slate">false positive</span>')
            hhtml += f"""
<div style="background:#0c1424;border:1px solid #182742;border-radius:12px;padding:9px 13px;margin:7px 0">
 <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center">
  <b style="font-size:12px">{esc(h['kind'])}</b>
  <span class="chip c-slate mono">{esc(h['call'])} · {esc(h['when'])}</span>
  <span class="chip c-blue mono">conf {h['conf']:.2f}</span>{vchip}
 </div>
 <div class="quote">“{esc(h['quote'])}”</div>
</div>"""
        st.markdown(hhtml or '<div class="empty-card">No fleet items match your search.</div>', unsafe_allow_html=True)

    with right:
        subs_html = ""
        for name, val in D["subs"].items():
            col = "#34d399" if val >= .85 else "#fbbf24" if val >= .6 else "#f43f5e"
            subs_html += f"""
<div style="margin:7px 0">
 <div style="display:flex;justify-content:space-between;font-size:11px;color:#a5b4cf">
  <span>{esc(name)}</span><span class="mono">{val:.0%}</span></div>
 <div style="height:7px;background:#0a1120;border-radius:5px;border:1px solid #16233c;margin-top:3px">
  <div style="height:100%;width:{val * 100:.0f}%;background:{col};border-radius:5px"></div></div>
</div>"""
        cap_note = (f'<div style="font-size:10.5px;color:#fda4af;margin-top:6px">score capped at {scn["cap"]} — critical conduct breach retained on record</div>'
                    if D["score"] >= scn["cap"] and scn["cap"] < 100 else "")
        grade_col = {"A": "#34d399", "B": "#22d3ee", "C": "#fbbf24", "D": "#f43f5e"}[D["grade"]]
        with card("qacard"):
            st.markdown(f"""
<div style="display:flex;align-items:baseline;gap:12px;flex-wrap:wrap">
 <span style="font-family:'Space Grotesk',sans-serif;font-size:15px;font-weight:600">QA score · {"final" if ss.finished else "provisional"}</span>
 <span style="font-family:'Space Grotesk',sans-serif;font-size:42px;font-weight:700;color:{grade_col}">{D['score']}</span>
 <span class="chip" style="color:{grade_col};border-color:{grade_col}">grade {D['grade']}</span>
</div>
{subs_html}{cap_note}
<div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:9px">
 <span class="chip c-green mono">{len(D['covered'])}/{len(D['pids'])} statements</span>
 <span class="chip c-red mono">{len(D['flags_vis'])} flags</span>
 <span class="chip c-amber mono">{D['acks']} acks</span>
</div>""", unsafe_allow_html=True)
            st.download_button("⬇ Audit report (HTML)", data=build_report(D),
                               file_name=f"complianceear_{ss.call_id}_audit.html", mime="text/html",
                               key=f"{ss.scenario}_dl_report")
            st.download_button("⬇ Transcript (.txt)", data=build_transcript(D),
                               file_name=f"complianceear_{ss.call_id}_transcript.txt", mime="text/plain",
                               key=f"{ss.scenario}_dl_txt")
            st.caption("Audit-ready export includes evidence quotes, entailment scores, reviewer verdicts and the full action log.")
        with card("audcard"):
            st.markdown('<div style="font-weight:600;font-size:13px;margin-bottom:6px">📜 Action log</div>', unsafe_allow_html=True)
            entries = ss.audit[-8:][::-1]
            html = "".join(
                f'<div class="mono" style="font-size:10.5px;color:#8fa1bd;margin:4px 0;line-height:1.5">'
                f'<span style="color:#67e8f9">{esc(a["t"])}</span> · {esc(a["msg"])}</div>' for a in entries)
            st.markdown(html or '<div class="empty-card">Accepts, verdicts and escalations are logged here.</div>',
                        unsafe_allow_html=True)


def render_benchmark():
    st.markdown('<div style="margin:26px 0 8px;font-family:\'Space Grotesk\',sans-serif;font-size:21px;font-weight:700">🧪 Gold-set benchmark <span class="chip c-slate mono">n = 412 · 3 seeds · 95% bootstrap CI</span> <span class="chip c-amber">illustrative seeded results</span></div>', unsafe_allow_html=True)
    rows = ""
    for b in BENCH:
        def bar(v, ci):
            return f"""
<div class="bench-track">
 <div class="bench-fill" style="width:{v * 100:.1f}%;background:linear-gradient(90deg,{b['col']}88,{b['col']})"></div>
 <div class="bench-ci" style="left:{max(0, (v - ci)) * 100:.1f}%;width:{min(1, 2 * ci) * 100:.1f}%"></div>
</div>"""
        rows += f"""
<div class="bench-row">
 <span class="bench-name" style="color:{b['col']}">{esc(b['name'])}</span>
 {bar(b['rec'], b['rec_ci'])}<span class="bench-val">recall {b['rec']:.2f} ±{b['rec_ci']:.3f}</span>
 {bar(b['prec'], b['prec_ci'])}<span class="bench-val">prec {b['prec']:.2f} ±{b['prec_ci']:.3f}</span>
 <span class="chip c-slate mono">p95 {b['lat']}</span><span class="chip c-slate mono">{b['cost']}/call</span>
</div>"""
    st.markdown(f"""
<div style="background:linear-gradient(165deg,#0e1728,#0b1322);border:1px solid #1d3350;border-radius:18px;padding:16px 18px">
 <div style="font-size:11px;color:#64748b;letter-spacing:1px;margin-bottom:6px">DISCLOSURE RECALL &nbsp;·&nbsp; VIOLATION PRECISION &nbsp;·&nbsp; LATENCY &nbsp;·&nbsp; COST</div>
 {rows}
 <div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:10px">
  <span class="chip c-cyan mono">slice EN-GB 0.97</span><span class="chip c-cyan mono">EN-US 0.96</span>
  <span class="chip c-cyan mono">EN-IN 0.95</span><span class="chip c-violet mono">ES pilot 0.93</span>
  <span class="chip c-green mono">ECE 0.031</span><span class="chip c-slate">frozen held-out set · DVC-versioned</span>
 </div>
 <div style="font-size:10.5px;color:#64748b;margin-top:8px">Demo numbers are seeded for the replay — swap in evals/report.json from your gold-set harness for real figures.</div>
</div>""", unsafe_allow_html=True)

    with st.expander("📐 Architecture & verification pipeline"):
        st.markdown("""
**Streaming pipeline** — each stage is a versioned module with typed inputs/outputs; every prediction carries confidence + evidence.
LiveTranscript.stream() -> Turn[speaker, t0, t1, text]
DialogueActTagger.tag(turn) -> Act[label, conf, span] (DeBERTa-v3-small)
DisclosureTracker.check(acts) -> Coverage[id, entailment, quote] (MiniLM NLI vs policy templates)
RiskClassifier.score(window) -> Flag[kind, sev, conf, rationale](multi-label head, calibrated)
NudgeEngine.decide(flags, cov) -> Nudge[script, conf] | Abstain (thresholds + verification)
SupervisorDashboard.publish() -> QA[score, evidence, verdicts]
- **Verification layer:** NLI cross-checks + rule checks + calibration before anything reaches the advisor; below-threshold items abstain into the human queue (try the *Insurance renewal* scenario).
- **Human-in-the-loop:** every verdict in the review queue feeds active learning.
- **Monitoring:** drift, quality and cost dashboards per language / domain / tenant.
- **Production serving:** FastAPI WebSocket + Redis workers, 4-bit quantised models, vLLM/ONNX CPU fallback, p95 < 2 s interactive.
        """)
    with st.expander("🪪 Model card & data governance"):
        st.markdown("""
- **Intended use:** advisor assistance and QA triage on financial sales/servicing calls. **Not** an autonomous decision-maker — high-stakes actions always require human review.
- **Models (production design):** Whisper-tiny streaming ASR · DeBERTa dialogue acts · MiniLM entailment for disclosure coverage · calibrated multi-label risk head · LLM teachers used only with verification filters.
- **Abstention:** prompts below the confidence threshold are held for humans (visible in this demo).
- **Privacy:** PII detection & redaction before storage/model calls (toggle in sidebar; ON by default), retention limits, deletion on request, GDPR-aligned DPAs.
- **Fairness:** per-language and dialect slice evaluation with native-speaker review; minimum per-slice thresholds.
- **Data:** synthetic scripted scenarios + public corpora (MultiWOZ, Banking77 intents) + regulator guidance; annotation guidelines with Cohen/Krippendorff agreement; licence register; DVC versioning.
- **Limitations:** English-first demo; sarcasm and heavy code-switching remain hard; entailment can over-match near-paraphrases — hence the verification layer.
        """)
    with st.expander("🗺 Roadmap to production"):
        st.markdown("""
**MVP (this app):** replay synthetic calls · live disclosure tracking · nudges with evidence · supervisor QA · audit export.

**Q1** customer vulnerability cues → **Q2** policy-as-text packs (editable live in this sidebar) → **Q3** explainable rule evidence → **Q4** marketplace/plugins, SOC 2, design-partner pilots.

**Production version:** telephony integration (Amazon Connect / Nuance-class streams), multi-jurisdiction policy packs, PII redaction at ingest, audit-ready reporting, per-seat subscription for advisors and QA teams.
        """)
    st.markdown("""
<div style="margin:22px 0 8px;display:flex;gap:8px;align-items:center;flex-wrap:wrap;color:#64748b;font-size:11px">
 <span style="display:inline-flex;gap:4px">
  <span style="width:9px;height:9px;border-radius:50%;background:#22d3ee;display:inline-block"></span>
  <span style="width:9px;height:9px;border-radius:50%;background:#818cf8;display:inline-block"></span>
  <span style="width:9px;height:9px;border-radius:50%;background:#f59e0b;display:inline-block"></span>
  <span style="width:9px;height:9px;border-radius:50%;background:#f43f5e;display:inline-block"></span>
  <span style="width:9px;height:9px;border-radius:50%;background:#34d399;display:inline-block"></span>
  <span style="width:9px;height:9px;border-radius:50%;background:#e879f9;display:inline-block"></span>
 </span>
 ComplianceEar v0.1 · MVP replay demo · synthetic seeded data · AI-assisted, human-reviewed · built with Streamlit
</div>""", unsafe_allow_html=True)


def render_live():
    ss = st.session_state
    scn = SCENARIOS[ss.scenario]
    now = time.monotonic()
    dt = min(now - ss.last_wall, 2.5)
    ss.last_wall = now
    if ss.playing and not ss.finished:
        ss.sim_t = min(ss.sim_t + dt * ss.speed, scn["duration"])
        if ss.sim_t >= scn["duration"]:
            ss.finished = True
            ss.playing = False
    D = derive()
    milestones(D)
    render_header(D)
    render_pipeline(D)
    render_timeline(D)
    c_trans, c_cov, c_nud = st.columns([1.3, 1.0, 1.0], gap="medium")
    with c_trans:
        with card("transcript_card"):
            st_html(transcript_doc(D), height=500, scrolling=False)
        render_flags(D)
    with c_cov:
        doc, h = coverage_doc(D)
        with card("coverage_card"):
            st_html(doc, height=h, scrolling=False)
    with c_nud:
        render_nudges(D)
    render_supervisor(D)
    render_benchmark()


# ----------------------------------------------------------------------------
# Sidebar — permanently visible control region
# ----------------------------------------------------------------------------
def sidebar():
    ss = st.session_state
    with st.sidebar:
        st.markdown(f"""
<div style="display:flex;align-items:center;gap:10px;margin:2px 0 4px">
 {LOGO}
 <div><div style="font-family:'Space Grotesk',sans-serif;font-weight:700;font-size:19px">
  Compliance<span style="background:linear-gradient(90deg,#22d3ee,#818cf8);-webkit-background-clip:text;background-clip:text;color:transparent">Ear</span></div>
 <div style="font-size:10px;color:#64748b;letter-spacing:1px">REPLAY CONSOLE · v0.1 MVP</div></div>
</div>""", unsafe_allow_html=True)
        st.selectbox("Call scenario", list(SCENARIOS.keys()),
                     format_func=lambda k: SCENARIOS[k]["title"], key="scenario",
                     on_change=lambda: fresh_call(st.session_state.scenario))
        label = "⏸ Pause" if ss.playing else ("↻ Replay call" if ss.finished else "▶ Resume")
        b1, b2 = st.columns(2)
        with b1:
            st.button(label, key="transport", type="primary", on_click=transport)
        with b2:
            st.button("⏮ Restart", key="restart", on_click=lambda: fresh_call(st.session_state.scenario))
        st.slider("Playback speed (×)", 0.5, 4.0, step=0.25, format="%.2f", key="speed")
        st.divider()
        st.caption("DETECTION THRESHOLDS · applied live")
        st.slider("Pressure / risk threshold", 0.30, 0.90, step=0.01, format="%.2f", key="thr_press",
                  help="Flags below this confidence abstain into the human review queue instead of firing.")
        st.slider("Nudge confidence threshold", 0.30, 0.90, step=0.01, format="%.2f", key="thr_nudge",
                  help="The nudge engine never prompts below this calibrated confidence — no autonomous high-stakes action.")
        st.caption("Below threshold → abstain & route to a human. Try the *Insurance renewal* scenario, then lower both sliders to ~0.45.")
        st.divider()
        st.caption("PRIVACY & CUES")
        st.toggle("🛡 PII redaction", key="pii", help="Redact names, account and policy numbers before display & export. ON by default.")
        st.toggle("💜 Vulnerability cues", key="vuln", help="Surface retiree / income-shock / dependent-child signals with accommodations.")
        st.divider()
        with st.expander("📜 Policy-as-text (live)"):
            st.text_area("Required statements", key=f"policy_{ss.scenario}", height=150,
                         help="One required disclosure per line. Edits re-shape the coverage ring instantly.")
            st.caption("One statement per line — the tracker re-verifies coverage against this pack live.")
        st.button("↺ Reset defaults & replay", key="reset_all", on_click=reset_defaults)
        st.markdown("""
<div style="margin-top:12px;font-size:10px;color:#64748b;line-height:1.7">
 Synthetic seeded data · no real customers · no API keys<br>
 <span class="chip c-slate">Whisper</span> <span class="chip c-slate">DeBERTa</span>
 <span class="chip c-slate">MiniLM NLI</span> <span class="chip c-slate">FastAPI·WS</span>
 <span class="chip c-slate">Redis</span> <span class="chip c-cyan">Streamlit demo</span>
</div>""", unsafe_allow_html=True)


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------
st.set_page_config(page_title="ComplianceEar · Live Compliance Console", page_icon="🎧",
                   layout="wide", initial_sidebar_state="expanded")
st.markdown(f"<style>{MAIN_CSS}</style>", unsafe_allow_html=True)
init_state()
sidebar()

if FRAGMENT_OK:
    @st.fragment(run_every=0.75)
    def live_floor():
        render_live()
else:
    def live_floor():
        render_live()
        if st.session_state.get("playing") and not st.session_state.get("finished"):
            time.sleep(0.7)
            st.rerun()

live_floor()