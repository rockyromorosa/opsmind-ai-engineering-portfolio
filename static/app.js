const $=s=>document.querySelector(s);
const form=$('#ask-form'),button=$('#send');
fetch('/api/health').then(r=>r.json()).then(data=>{
   $('#doc-count').textContent=data.documents;
   $('#answer-mode').textContent=data.ai_enabled?'LLM + embeddings':'Offline source search';
}).catch(()=>{$('#answer-mode').textContent='Unavailable';});
for(const b of document.querySelectorAll('[data-question]'))
   b.addEventListener('click',()=>{$('#question').value=b.dataset.question;form.requestSubmit();});
const el=(tag,className,content='')=>{const n=document.createElement(tag);if(className)n.className=className;n.textContent=content;return n;};
form.addEventListener('submit',async e=>{
   e.preventDefault();const question=$('#question').value.trim();if(question.length<3)return;
   button.disabled=true;button.textContent='Searching…';$('#response').replaceChildren(el('div','empty','Searching fictional records…'));
   try{
      const r=await fetch('/api/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question})});
      if(!r.ok)throw new Error('Unable to complete the request.');
      const data=await r.json(),wrap=document.createElement('div');
      wrap.appendChild(el('h3','','Answer · '+data.mode.replaceAll('_',' ')),el('p','mode-line','Retrieval: '+data.retrieval),el('div','answer',data.answer));
      if(data.warning)wrap.appendChild(el('p','warning',data.warning));
      if(data.sources.length){wrap.appendChild(el('h3','','Supporting records'));
         for(const source of data.sources){const div=el('div','source');div.appendChild(el('b','',source.id+' · '+source.title),el('span','',source.category),el('p','',source.excerpt));wrap.appendChild(div);}}
      $('#response').replaceChildren(wrap);
   }catch(err){$('#response').replaceChildren(el('p','warning',err.message));}
   finally{button.disabled=false;button.textContent='Ask →';}
});
