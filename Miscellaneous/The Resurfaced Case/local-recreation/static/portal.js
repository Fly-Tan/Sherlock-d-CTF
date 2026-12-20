'use strict';
const $=s=>document.querySelector(s);
async function api(url,method='GET',data){const res=await fetch(url,{method,headers:data?{'Content-Type':'application/json'}:{},body:data?JSON.stringify(data):undefined});const value=await res.json();if(!res.ok)throw new Error(value.error);return value;}
function display(profile){$('#login-view').hidden=true;$('#profile-view').hidden=false;$('#clearance').textContent=['','I','II','III','IV','V','VI','VII'][profile.clearance];$('#profile-form').elements.displayName.value=profile.displayName;$('#profile-form').elements.department.value=profile.department;}
$('#login-form').addEventListener('submit',async e=>{e.preventDefault();try{display((await api('/api/login','POST',Object.fromEntries(new FormData(e.target)))).profile);$('#message').textContent='Identity verified. Your assignment is filed under SY-221B.';}catch(err){$('#message').textContent=err.message;}});
$('#profile-form').addEventListener('submit',async e=>{e.preventDefault();try{const {displayName,department}=Object.fromEntries(new FormData(e.target));display((await api('/api/profile','PATCH',{displayName,department})).profile);$('#message').textContent='Personnel record updated.';}catch(err){$('#message').textContent=err.message;}});
$('#enter-archive').addEventListener('click',async()=>{try{await api('/api/archive/status');location.href='/archive';}catch(err){$('#message').textContent=err.message;}});
$('#logout').addEventListener('click',async()=>{await api('/api/logout','POST',{});location.reload();});
api('/api/profile').then(v=>display(v.profile)).catch(()=>{});
