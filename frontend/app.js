const API = "http://127.0.0.1:8000";
let allFiches = [];
const $ = (id) => document.getElementById(id);

async function loadFiches() {
  $("analysisGrid").innerHTML = '<div class="loading">Chargement...</div>';
  try {
    const r = await fetch(`${API}/api/fiches`);
    if (!r.ok) throw new Error("API indisponible");
    allFiches = await r.json();
    renderStats(); renderFiches();
  } catch (e) {
    $("analysisGrid").innerHTML = `<div class="notice">Impossible de joindre l'API. Vérifiez que le serveur Python est démarré sur ${API}.</div>`;
  }
}
function renderStats() {
  const domains = ["Hématologie","Biochimie","Bactériologie"];
  $("stats").innerHTML = domains.map((d,i)=>`<div class="stat"><span>${d}</span><strong>${allFiches.filter(f=>f.domaine===d).length} fiches</strong></div>`).join("");
}
function renderFiches() {
  const q = $("searchInput").value.toLowerCase().trim();
  const domain = $("domainFilter").value;
  const list = allFiches.filter(f => (domain==="Tous"||f.domaine===domain) &&
    Object.values(f).join(" ").toLowerCase().includes(q));
  $("resultCount").textContent = `${list.length} résultat(s)`;
  $("analysisGrid").innerHTML = list.length ? list.map(f => `
    <article class="analysis-card" data-id="${f.id}">
      <span class="tag ${f.domaine==="Biochimie"?"bio":f.domaine==="Bactériologie"?"bac":""}">${f.domaine}</span>
      <h3>${escapeHtml(f.nom)}</h3><p>${escapeHtml(f.objectif||"Fiche technique d'analyse biologique.")}</p>
      <div class="card-foot"><span>${f.id}</span><span>Consulter la fiche →</span></div>
    </article>`).join("") : '<div class="loading">Aucune analyse ne correspond à votre recherche.</div>';
  document.querySelectorAll(".analysis-card").forEach(card=>card.addEventListener("click",()=>showDetail(card.dataset.id)));
}
function escapeHtml(s="") { return String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c])); }
const labels = {
 objectif:"Objectif de l'analyse",echantillon:"Échantillon requis",prelevement:"Prélèvement",
 conservation:"Transport et conservation",methode:"Principe et méthode",materiel:"Matériel nécessaire",
 reactifs:"Réactifs",protocole:"Technique pratique / étapes",parametres:"Paramètres mesurés",
 valeurs:"Valeurs de référence",exemple:"Exemple pratique pédagogique",interpretation:"Éléments d'interprétation",
 erreurs:"Sources d'erreurs",qualite:"Contrôle qualité",securite:"Sécurité biologique",loinc:"Code LOINC",
 references:"Références et documentation"
};
async function showDetail(id) {
  const f = allFiches.find(x=>x.id===id);
  if (!f) return;
  $("catalogueView").classList.add("hidden"); $("ressourcesView").classList.add("hidden");
  $("detailView").classList.remove("hidden");
  const blocks = Object.entries(labels).map(([key,label])=>f[key]?`
    <article class="info-block ${["protocole","exemple","interpretation","qualite","securite"].includes(key)?"wide":""}">
      <h3>${label}</h3><p>${escapeHtml(f[key])}</p></article>`:"").join("");
  $("detailContent").innerHTML = `<div class="detail-head"><span class="tag">${f.domaine}</span><h1>${escapeHtml(f.nom)}</h1><p>${escapeHtml(f.synonymes||"")} · Référence ${f.id}</p></div><div class="detail-grid">${blocks}</div>`;
  window.scrollTo(0,0);
}
function switchView(view) {
  $("catalogueView").classList.toggle("hidden",view!=="catalogue");
  $("detailView").classList.add("hidden");
  $("ressourcesView").classList.toggle("hidden",view!=="ressources");
  if ($("guideView")) $("guideView").classList.toggle("hidden",view!=="guide");
  document.querySelectorAll(".nav").forEach(n=>n.classList.toggle("active",n.dataset.view===view));
}
document.querySelectorAll(".nav").forEach(n=>n.addEventListener("click",()=>switchView(n.dataset.view)));
$("backBtn").addEventListener("click",()=>switchView("catalogue"));
$("searchInput").addEventListener("input",renderFiches);
$("domainFilter").addEventListener("change",renderFiches);
$("refreshBtn").addEventListener("click",loadFiches);

$("pubmedBtn").addEventListener("click",async()=>{
  const q=$("pubmedQuery").value.trim(), out=$("pubmedResults");
  if(q.length<3){out.textContent="Saisissez au moins 3 caractères.";return;}
  out.textContent="Recherche en cours...";
  try{
    const r=await fetch(`${API}/api/externe/pubmed?q=${encodeURIComponent(q)}`);
    const data=await r.json(); if(!r.ok) throw new Error(data.detail||"Erreur");
    out.innerHTML=data.articles.length?data.articles.map(a=>`<div class="external-item"><a target="_blank" href="${a.url}">${escapeHtml(a.title)}</a><span>${escapeHtml(a.journal)} · ${escapeHtml(a.date)}</span></div>`).join(""):"Aucun article trouvé.";
  }catch(e){out.textContent="Service indisponible : "+e.message;}
});
$("medlineBtn").addEventListener("click",async()=>{
  const q=$("loincQuery").value.trim(),out=$("medlineResults");
  if(!q){out.textContent="Entrez un code LOINC.";return;}
  out.textContent="Recherche en cours...";
  try{
    const r=await fetch(`${API}/api/externe/medlineplus?loinc=${encodeURIComponent(q)}`);
    const data=await r.json(); if(!r.ok) throw new Error(data.detail||"Erreur");
    const feed=data.result?.feed;
    if(feed?.entry?.length) out.innerHTML=feed.entry.map(x=>`<div class="external-item"><a target="_blank" href="${x.link?.[0]?.href||"#"}">${escapeHtml(x.title?.["_content"]||x.title||"Ressource MedlinePlus")}</a><span>${escapeHtml(x.summary?.["_content"]||"")}</span></div>`).join("");
    else out.textContent="Aucune fiche correspondante retournée. Vérifiez le code LOINC ou essayez un autre examen.";
  }catch(e){out.textContent="Service indisponible : "+e.message;}
});
async function loadGuide(){
  const el=$("guideContent"); if(!el) return;
  try {
    const r=await fetch(`${API}/api/guide`); const data=await r.json();
    el.innerHTML=Object.entries(data.domaines).map(([name,topics])=>`
      <article class="resource-card"><span class="tag">${escapeHtml(name)}</span><h3>Programme — ${escapeHtml(name)}</h3>
      <ol>${topics.map(t=>`<li style="margin:8px 0;color:#5e7184;font-size:13px">${escapeHtml(t)}</li>`).join("")}</ol></article>`).join("");
  } catch(e){el.textContent="Le programme n'a pas pu être chargé.";}
}
loadGuide();
loadFiches();
