# -*- coding: utf-8 -*-
r"""
產生「限制版」棋士研究室：網站\me\index.html
（給職協官網連過來用：只看得到自己、只有總覽和對局檢討、不用登入）

做法：拿完整版 網站\index.html 當底，套用下面的修改後另存一份。完整版本身不會被改動。
完整版以後有更新，再執行一次這個程式，限制版就會跟上。

執行：在這個資料夾雙擊「產生限制版.bat」，或 python 產生限制版.py
"""
import os, re, sys
sys.stdout.reconfigure(encoding="utf-8")

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "..")   # 這個程式放在「網站\工具」裡
SRC = os.path.join(SITE, "index.html")
OUT_DIR = os.path.join(SITE, "me")
OUT = os.path.join(OUT_DIR, "index.html")

s = open(SRC, encoding="utf-8").read()


def rep(a, b, n=1):
    global s
    c = s.count(a)
    if c != n:
        sys.exit(f"找不到要修改的地方（{c} 處，應該 {n} 處）：{a[:80]}")
    s = s.replace(a, b)


# 1. 標題、localStorage 鍵（同一個網站，設定不要和完整版混在一起）
rep("<title>棋士研究室</title>", "<title>棋士研究室｜我的 AI 分析</title>")
rep('const LSK="go-lab-v2";', 'const LSK="go-lab-me-v1";')

# 2. 讀資料：data/… 改從這位棋士的資料包拿
rep("if(/^data\\//.test(url))return fsRead(url.slice(5).replace(/\\?.*$/,\"\"),ms);",
    "if(/^data\\//.test(url))return meData(url.slice(5).replace(/\\?.*$/,\"\"));")

# 3. 只開總覽、對局檢討（其他頁一律回總覽）
rep("function go(p){\n", "function go(p){\n  if(p!==\"ed\"&&!ME_PAGES.includes(p))p=\"ov\";   /* 限制版 */\n")

# 4. 對手強弱：對手的資料放在 RANK.opp（只有計算需要的幾欄），母體裡的其他棋士都匿名
rep("function qfRow(name){\n  if(!RANK)return null;\n",
    "function qfRow(name){\n  if(!RANK)return null;\n  if(RANK.opp){const o=RANK.opp[name]||RANK.opp[foldName(name)];if(o)return o}   /* 限制版 */\n")

# 5. 「頂尖棋士是誰」不顯示名字
rep("name:best[0]", "name:\"\"", 3)   # 官子、布局（合併版）、其他項目各一處

# 6. 不提供下載 SGF（棋譜庫功能沒開）：按鈕還在（綁定程式要用）但藏起來
rep('const sgfBtn=id=>`<button type="button" id="${id}"', 'const sgfBtn=id=>`<button type="button" hidden id="${id}"')

# 7. 登入畫面的說明文字
rep("<p>職業棋士的 AI 研究工具：能力分析、排行榜、布局與定石、棋形搜尋。</p>",
    "<p>你的 AI 分析：能力總覽、每一盤棋的檢討。</p>")

# 7b. 分析報告裡「用布局樹準備對局」的建議拿掉（限制版沒有布局研究）
rep("  o5.push(`要準備對局時，用<b>布局樹</b>看對手從第 1 手開始各選了什麼、各自的勝率，可以找出勝率低的分枝把對手引過去。`+lnk(\"打開布局樹\",\"fu:tree\"));\n", "")

# 7c. 比較對象只有「台灣」（點了也不會變回全部）
rep("  S.ovReg=k===\"all\"?[]:(a.includes(k)?a.filter(x=>x!==k):a.concat([k]));\n  S.rkMore=50;", "  S.ovReg=[\"TW\"];   /* 限制版：只和台灣棋士比 */\n  S.rkMore=50;")

# 8. 隱藏用不到的介面
CSS = """
/* ===== 限制版：只有總覽、對局檢討；不能換研究對象 ===== */
#nav button:not([data-p="ov"]):not([data-p="md"]){display:none!important}
#searchForm,#acct,#navAd{display:none!important}
#regSeg button:not([data-r="TW"]){display:none!important}
[data-goto-rk],[data-goto-dt],[data-goad],[data-ins]:not([data-ins^="ph:"]){display:none!important}
.uplast{pointer-events:none;text-decoration:none!important}
.mebar{max-width:1240px;margin:0 auto;padding:6px 16px 0;font-size:12.5px;color:var(--muted)}
"""
rep('</style>\n\n<div class="login" id="login">', CSS + '</style>\n\n<div class="login" id="login">')

# 9. 啟動：不登入，讀網址 #k= 的資料包
ME = r"""
/* @@ME ============================================================
   限制版（職協官網的棋士專區連過來）
   網址：…/qishi-lab/me/#k=<這位棋士的金鑰>（# 後面的字不會送到任何伺服器）
   讀 Firestore 的 pub/<金鑰>：只有這位棋士的對局、他的對手做「對手強弱」計算要的幾個數字、
   以及「排第幾」用的母體（其他棋士的名字都換成代號）。資料包由 me-admin.html 產生。
   ============================================================ */
const ME={pkg:null,key:""};
const ME_PAGES=["ov","md"];
async function meReadText(colName,name){
  const col=FS.db.collection(colName),d=await fsW(col.doc(name).get());
  if(!d.exists){const e=new Error("沒有資料");e.code="not_found";throw e}
  const h=d.data(),n=h.n||1,rest=[];
  for(let i=1;i<n;i++)rest.push(fsW(col.doc(name+"~"+i).get()));
  const parts=[h.z.toUint8Array()];
  for(const c of await Promise.all(rest)){if(!c.exists)throw new Error("資料不完整（缺一段）");parts.push(c.data().z.toUint8Array())}
  let len=0;parts.forEach(p=>len+=p.length);const all=new Uint8Array(len);let o=0;parts.forEach(p=>{all.set(p,o);o+=p.length});
  return await fsUngz(all);
}
/* 頁面原本讀的資料檔 → 資料包裡對應的部分 */
async function meData(name){
  const P=ME.pkg;
  if(P){
    if(name==="index.json")return P.index;
    if(name==="rank.json"){
      const R=P.rank;
      /* 對手那幾欄存成 {名字:[[欄位,值],…]}，展開成和母體一樣長的一列 */
      if(R.oppC&&!R.opp){R.opp={};const L=R.k.length;for(const nm in R.oppC){const row=new Array(L).fill(null);row[0]=nm;R.oppC[nm].forEach(([i,v])=>row[i]=v);R.opp[nm]=row}}
      return R;
    }
    if(name==="s0.json")return {g:P.recs};
    if(name==="uploads.json")return {b:[{id:1,kind:"upload",at:P.gen,add:P.recs.length}]};
  }
  const e=new Error("限制版沒有 "+name);e.code="not_found";throw e;
}
async function meInit(){
  const L=document.getElementById("login"),msg=document.getElementById("loginMsg");
  L.hidden=false;document.getElementById("loginForm").hidden=true;
  const k=new URLSearchParams(location.hash.slice(1)).get("k")||"";
  if(!/^[A-Za-z0-9_-]{20,80}$/.test(k)){msg.textContent="請從職協官網的「職業棋士專區」打開這個頁面。";return}
  if(!FB_CONFIG.apiKey){msg.textContent="網站還沒有設定 Firebase。";return}
  if(!("DecompressionStream" in window)){msg.textContent="這個瀏覽器版本太舊，請改用最新版的 Chrome、Edge 或 Safari。";return}
  try{FS.app=firebase.initializeApp(FB_CONFIG,"qishi-me");FS.db=FS.app.firestore()}
  catch(e){msg.textContent="無法連線（"+((e&&e.message)||e)+"）。";return}
  msg.textContent="載入你的資料…";
  try{ME.pkg=JSON.parse(await meReadText("pub",k));ME.key=k}
  catch(e){
    msg.textContent=e.code==="not_found"||e.code==="not_granted"?"這個連結已經失效，請回職協官網重新打開。"
      :e.code==="unavailable"?"網路連不上，請確認網路後重新整理。":"載入失敗（"+((e&&e.message)||e)+"），請重新整理再試。";
    return;
  }
  if(!ME.pkg||!ME.pkg.name||!Array.isArray(ME.pkg.recs)){msg.textContent="資料格式不對，請通知海峰棋院。";return}
  if(!ME.pkg.recs.length){msg.textContent=ME.pkg.name+"：目前還沒有你的 AI 分析棋譜。";return}
  S.subject=ME.pkg.name;S.ovReg=["TW"];   /* 比較對象固定台灣 */
  L.hidden=true;
  const bar=document.createElement("div");bar.className="mebar";
  bar.textContent=`${ME.pkg.name} 的 AI 分析 · 資料更新：${String(ME.pkg.gen||"").slice(0,10)} · 由海峰棋院提供，僅供本人參考`;
  const wrap=document.querySelector(".wrap");if(wrap)wrap.insertBefore(bar,wrap.firstChild);
  boot();
}
meInit();
/* @@ME-END */
"""
rep("fsInit();\n/* @@FS-END */", "/* 限制版不登入：fsInit 不執行 */\n/* @@FS-END */\n" + ME)

os.makedirs(OUT_DIR, exist_ok=True)
open(OUT, "w", encoding="utf-8", newline="").write(s)
print("已產生：", os.path.normpath(OUT))
