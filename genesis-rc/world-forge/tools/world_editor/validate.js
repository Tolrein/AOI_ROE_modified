function validate(){
 let a=[],add=(type,msg,i='')=>a.push({type,msg:L(msg),i}),dict=k=>new Set([...D.rows.flatMap(t=>[...t.groups,...(t.suggested||[])].map(r=>r[k])),...P.dictionary.filter(x=>x.type==(k==1?'culture':'religion')).map(x=>x.name)])
 let cultures=dict(1),religions=dict(2)
 if(historic(P.b))for(const d of values(P.b===2?worldBG.countries:worldBG.prior)){cultures.add(d.primary_culture);religions.add(d.religion)}
 let known=[new Set(real(1)),new Set(real(2))],unknown=new Set()
 for(let item of P.dictionary)if(!item.name||P.dictionary.filter(q=>q.name===item.name&&item.type===q.type).length>1)add('E','Słownik|Dictionary')
 for(let [k,v] of entries(P.templates))if(v.some(x=>x<0)||sum(v)!==100)add('E','Σ % '+k)
 for(let i of ids){
 let t=V[i]
 if(t.owner&&!S[t.owner]||t.control&&!S[t.control])add('E','Tag?',i)
 if(t.low>t.high&&t.high>0)add("W","Zakres|Range",i)
 if(t.people<0||t.pop<0||t.low<0||t.high<0||t.fort<0||t.capacity<0||!Number.isInteger(t.pop)||!Number.isInteger(t.people)||sum(t.counts)!=t.pop||t.people&& !sum(t.groups.map(r=>r[3])))add('E','POP',i)
 if(t.groups.some(r=>!rates[r[0]]||!cultures.has(r[1])||!religions.has(r[2])||r[3]<0))add('E','Grupa POP|POP group',i)
 if(!D.goods.includes(t.good))add('E','Towar|Goods',i)
 for(let g of t.groups)for(let k of [1,2])if(!known[k-1].has(g[k])&&!P.dictionary.some(d=>d.name===g[k]&&d.type===(k===1?'culture':'religion')&&known[k-1].has(d.key)))unknown.add(g[k])
 if(t.owner&&!t.pop)add('W','Kontrola przy 0 POP|Control at zero POP',i)
 if(t.capacity&&t.pop>t.capacity)add("W","Pojemność|Capacity",i)
 if(t.port&&!T[i].port)add('W','Port poza BAR|Non-BAR port',i)
 if(t.high&& (t.people>t.high||t.people<t.low))add('W','Poza widełkami|Outside range',i)
 }
 for(let x of unknown)add('W','Brak mapowania BAR • '+x+'|No BAR mapping • '+x)
 for(let [k,d] of entries(G)){
 let s=S[k];if(!/^[A-Z0-9]{3}$/.test(k)||s.tag!==k||s.subject&&!S[s.subject]||s.member&&(!Number.isInteger(seats(k))||seats(k)<1))add('E',k+' • tag / mandaty|'+k+' • tag / seats')
 if(s.culture&&!cultures.has(s.culture)||s.religion&&!religions.has(s.religion)||s.treasury<0||s.manpower<0||[s.trust,s.ready].some(x=>x<0||x>100))add('E',k+' • dane państwa|'+k+' • country data')
 if(!d.ids.includes(+s.cap))add('E',k+' • stolica|'+k+' • capital',s.cap)
 if(d.ids.length>1){let seen=new Set([d.ids[0]]);for(let i of seen)for(let j of T[i].neighbors.split(' '))if(V[j]?.owner==k)seen.add(+j)
 if(seen.size<d.ids.length)add('W',k+' • enklawa|'+k+' • enclave',d.ids[0])}
 }
 for(let [j,i] of entries(P.sites))if(!D.sites[j]||!V[i])add('E','FVTE '+j)
 if(P.conf.leader&&!S[P.conf.leader]?.member)add('E','Szofet|Shofet')
 for(let [k,n] of entries(P.conf))if(typeof n=='number'&&(n<0||k!='treasury'&&n>100||k=='integration'&&!(P.b===2&&!Object.values(S).some(s=>s.member)&&n===0)&&![1,2,3].includes(n)))add('E',k)
 for(let i in P.edits)if(!V[i]||+i!=P.edits[i].id)add('E','ID '+i)
 add('I','Rekonstrukcja • przypisania FVTE niepewne|Reconstruction • uncertain FVTE positions')
 return a
}
