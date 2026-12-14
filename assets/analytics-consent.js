(() => {
  "use strict";
  const key = "lsg-analytics-choice-v1";
  const panel = document.getElementById("analytics-choice");
  if (!panel) return;
  let choice = null;
  try { choice = localStorage.getItem(key); } catch (_) {}
  let loaded = false;
  function start() {
    if (loaded) return;
    loaded = true;
    window.clarity = window.clarity || function(){ (window.clarity.q = window.clarity.q || []).push(arguments); };
    window.clarity("consentv2", {analytics_Storage:"granted",ad_Storage:"denied"});
    const tag = document.createElement("script");
    tag.async = true;
    tag.src = "https://www.clarity.ms/tag/zrszqgs1o1";
    document.head.appendChild(tag);
  }
  function save(value) {
    try { localStorage.setItem(key,value); } catch (_) {}
    choice = value;
    panel.hidden = true;
    if(value === "allow") start();
    else if(loaded) {
      window.clarity("consentv2",{analytics_Storage:"denied",ad_Storage:"denied"});
      location.reload();
    }
  }
  if(choice === "allow") start();
  else if(choice !== "deny") panel.hidden = false;
  document.getElementById("analytics-allow").addEventListener("click",()=>save("allow"));
  document.getElementById("analytics-deny").addEventListener("click",()=>save("deny"));
  document.getElementById("analytics-settings").addEventListener("click",()=>{ panel.hidden=false; document.getElementById("analytics-deny").focus(); });
})();
