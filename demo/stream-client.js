/* SSE client: cursor resume, dedupe by seq. Local server only. */
(function(){ "use strict";
  var btn=document.getElementById("streamBtn"); if(!btn) return;
  var status=document.getElementById("streamStatus"), list=document.getElementById("streamEvents");
  var cursor=0, seen={}, es=null;
  btn.addEventListener("click",function(){
    if(es){ es.close(); es=null; btn.textContent="Connect stream"; return; }
    es=new EventSource("/api/stream?cursor="+cursor+"&interval_ms=50");
    btn.textContent="Disconnect";
    es.addEventListener("scout",function(ev){ var d=JSON.parse(ev.data);
      if(seen[d.seq]) return; seen[d.seq]=1; cursor=d.seq;
      status.textContent="Streaming… seq "+d.seq+" · "+d.team+" "+d.ability+" @ t+"+d.round_time_s+"s ("+d.zone+")";
      var li=document.createElement("li");
      li.textContent="#"+d.seq+" "+d.team+" · "+d.ability+" · "+d.side+" · t+"+d.round_time_s+"s · "+d.zone;
      list.prepend(li); while(list.children.length>12) list.lastChild.remove(); });
    es.addEventListener("done",function(ev){ var d=JSON.parse(ev.data);
      status.textContent="Stream complete: "+d.sent+" events, next_cursor="+d.next_cursor+" / total "+d.total+". Reconnect resumes from cursor.";
      es.close(); es=null; btn.textContent="Connect stream"; });
    es.onerror=function(){ status.textContent="Stream unavailable — run python3 app.py and open http://127.0.0.1:8765 (static demo has no backend). Cursor kept at "+cursor+"."; };
  });
})();
