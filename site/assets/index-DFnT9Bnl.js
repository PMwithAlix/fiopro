function a(n){try{const t=new URL(n,window.location.origin);return/^\/(api|media)\//.test(t.pathname)?`${t.pathname}${t.search}`:n}catch{return n}}export{a as s};
