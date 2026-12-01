(function(){
  var main=document.getElementById('text'),box=document.getElementById('find');if(!main||!box)return;
  var q=box.querySelector('input'),out=box.querySelector('output'),prev=box.querySelector('.prev'),next=box.querySelector('.next'),hits=[],cur=-1,t;
  function clear(){hits.forEach(function(m){var p=m.parentNode;p.replaceChild(document.createTextNode(m.textContent),m);p.normalize();});hits=[];cur=-1;}
  function run(){clear();var s=q.value.trim();if(s.length<2){out.textContent='';return;}
    var low=s.toLowerCase(),w=document.createTreeWalker(main,NodeFilter.SHOW_TEXT,null),nodes=[],n;
    while(n=w.nextNode()){if(n.parentNode.closest('.note,h1'))continue;nodes.push(n);}
    nodes.forEach(function(node){var txt=node.nodeValue,i=txt.toLowerCase().indexOf(low),last=0,frag=null;
      while(i>-1){frag=frag||document.createDocumentFragment();frag.appendChild(document.createTextNode(txt.slice(last,i)));var m=document.createElement('mark');m.className='hit';m.textContent=txt.slice(i,i+s.length);frag.appendChild(m);hits.push(m);last=i+s.length;i=txt.toLowerCase().indexOf(low,last);if(hits.length>2000)break;}
      if(frag){frag.appendChild(document.createTextNode(txt.slice(last)));node.parentNode.replaceChild(frag,node);}});
    out.textContent=hits.length?hits.length+' found':'No matches';if(hits.length)go(0);}
  function go(i){if(!hits.length)return;if(cur>-1)hits[cur].classList.remove('cur');cur=(i+hits.length)%hits.length;hits[cur].classList.add('cur');hits[cur].scrollIntoView({block:'center'});out.textContent=(cur+1)+' of '+hits.length;}
  q.addEventListener('input',function(){clearTimeout(t);t=setTimeout(run,250);});
  q.addEventListener('keydown',function(e){if(e.key==='Enter'){e.preventDefault();go(cur+(e.shiftKey?-1:1));}});
  next.addEventListener('click',function(){go(cur+1);});prev.addEventListener('click',function(){go(cur-1);});
})();
