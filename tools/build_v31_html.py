# -*- coding: utf-8 -*-
"""v30 -> v31 HTML：加「导入图片」按钮与逻辑。"""
import os, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
src = os.path.join(BASE, "dist", "ClashLabAnnotator_Desktop_v30.html")
t = open(src, encoding="utf-8").read()
t = re.sub(r"<title>.*?</title>", "<title>ClashLab 阵型标注（桌面版 v3.1 · 53图库+导入）</title>", t, count=1)
t = t.replace("<h3>30 秒上手（桌面版 v3.0 · 53 图库）</h3>", "<h3>30 秒上手（桌面版 v3.1 · 53 图库 + 导入图片）</h3>")
t = t.replace('<button id="btnPre" class="sec">自动预标注</button>',
              '<button id="btnPre" class="sec">自动预标注</button><button id="btnImport" class="sec">导入图片…</button>', 1)
js = r'''
(function(){
  function ready(fn){ var n=0; (function tick(){ n++; if(window.pywebview&&pywebview.api&&document.getElementById('btnImport')){ try{fn();}catch(e){} } else if(n<300){ setTimeout(tick,80); } })(); }
  ready(function(){
    var btn = document.getElementById('btnImport');
    if(!btn) return;
    btn.onclick = function(){
      if(!window.pywebview||!pywebview.api||!pywebview.api.open_image){ toast('当前环境不支持导入'); return; }
      var b = this; b.disabled = true; b.textContent = '导入中…';
      pywebview.api.open_image().then(function(r){
        b.disabled = false; b.textContent = '导入图片…';
        if(!r || !r.ok){ if(r && r.reason === 'cancelled') return; toast('导入失败：'+((r&&r.error)||'unknown')); return; }
        var items = r.items || [];
        var added = 0;
        items.forEach(function(it){
          if(it.error){ toast('跳过：'+it.name); return; }
          IMGIDS.push(it.id); IMAGES.push(it.data_url); state.push({corners:[],buildings:[]});
          added++;
        });
        if(!added){ toast('没有导入图片'); return; }
        draw(); loadImage(IMGIDS.length-1); updateUI();
        document.getElementById('tip').textContent = tipText();
        toast('导入 '+added+' 张，已切到新图');
      }).catch(function(e){ b.disabled=false; b.textContent='导入图片…'; toast('导入异常：'+e); });
    };
  });
})();
'''
t = t.replace("</script></body></html>", js + "\n</script></body></html>")
dst = os.path.join(BASE, "dist", "ClashLabAnnotator_Desktop_v31.html")
open(dst, "w", encoding="utf-8", newline="\n").write(t)
print("v31 html", len(t), "bytes")
