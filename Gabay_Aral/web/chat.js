// Browser UI: no credentials in client; textContent prevents HTML injection.
const form = document.querySelector("#chat"), input = document.querySelector("#message"),
  messages = document.querySelector("#messages"), status = document.querySelector("#status"),
  reset = document.querySelector("#reset"), send = document.querySelector("#send"),
  welcome = document.querySelector("#welcome"), mode = document.querySelector("#mode"),
  count = document.querySelector("#count"), loading = document.querySelector("#loading"),
  conversation = document.querySelector(".conversation");
const promptButtons = [...document.querySelectorAll("[data-prompt]")];
let ready = false, busy = false;
const labels = {
  search_knowledge:"PDF knowledge retrieval", plan_study:"Study planner",
  calculate_score:"Score calculator", generate_quiz:"Practice quiz"
};
function controlState() {
  reset.disabled = !ready || busy;
  send.disabled = !ready || busy || !input.value.trim();
  promptButtons.forEach(b=>b.disabled=!ready||busy);
  count.textContent = input.value.length + " / 1500";
}
function setBusy(value) {busy=value; loading.hidden=!value; controlState();}
function scrollBottom() {conversation.scrollTop=conversation.scrollHeight;}
function setMode(value) {
  mode.className="mode"+(value==="demo"?" demo":"");
  mode.replaceChildren();
  const dot=document.createElement("span");dot.className="mode-dot";
  mode.append(dot,document.createTextNode(value==="gemini"?"Gemini AI":"Local demo · No API key"));
  mode.title=value==="gemini"?"Model-selected tool calling":"Deterministic mode: limited prompts; no live model calls.";
}
function addMessage(role, message, trace=[], sources=[]) {
  welcome.hidden=true;
  const row=document.createElement("article");row.className="message-row "+role;
  const avatar=document.createElement("div");avatar.className="avatar "+role;
  avatar.textContent=role==="user"?"YOU":"g.";avatar.setAttribute("aria-hidden","true");
  const content=document.createElement("div");content.className="message-content";
  const label=document.createElement("span");label.className="message-label";label.textContent=role==="user"?"You":"Gabay Aral";
  const bubble=document.createElement("div");bubble.className="message-bubble";bubble.textContent=message;
  content.append(label,bubble);
  if(trace.length){
    const tools=document.createElement("div");tools.className="trace";tools.setAttribute("aria-label","Tool activity");
    for(const item of trace){
      const badge=document.createElement("span");
      badge.className=item.status==="ok"?"":"warn";
      badge.textContent=(item.status==="ok"?"✓ ":item.status==="no_match"?"No match · ":"! ")+(labels[item.tool]||item.tool);
      tools.append(badge);
    }
    content.append(tools);
  }
  if(sources.length){
    const section=document.createElement("div");section.className="source-links";
    const title=document.createElement("strong");title.textContent="Source PDFs";section.append(title);
    for(const source of sources){
      // Only same-origin links to the server's read-only PDF directory.
      if(!source.file || !/^[A-Za-z0-9_.-]+\.pdf$/.test(source.file))continue;
      const link=document.createElement("a");
      link.href="/sources/"+encodeURIComponent(source.file)+"#page="+Number(source.bundled_pdf_page);
      link.target="_blank";link.rel="noopener noreferrer";
      link.textContent=source.document+" · Original PDF p. "+source.original_pdf_page+" ↗";
      link.title=source.publisher+" | "+source.license;
      section.append(link);
    }
    content.append(section);
  }
  if(role==="user"){row.append(content,avatar);}else{row.append(avatar,content);}
  messages.append(row);scrollBottom();
}
async function request(path, body) {
  const options=body===undefined?{}:{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)};
  const response=await fetch(path,options);
  const result=await response.json();
  if(!response.ok)throw new Error(typeof result.detail==="string"?result.detail:"Check the request and try again.");
  return result;
}
async function submitMessage(message){
  if(!message||!ready||busy)return;
  input.value="";setBusy(true); status.textContent="Preparing your learning response…";
  try {
    const result=await request("/api/chat",{message});
    addMessage("user",message);
    addMessage("assistant",result.answer,result.trace||[],result.sources||[]);
    setMode(result.mode);
    status.textContent=result.trace?.length?"Tool activity shown below the response.":"Ready for your next question.";
  }catch(error){input.value=message;status.textContent=error.message;}
  finally{setBusy(false);input.focus();scrollBottom();}
}
form.addEventListener("submit",e=>{e.preventDefault();submitMessage(input.value.trim());});
input.addEventListener("input",controlState);
input.addEventListener("keydown",e=>{if(e.key==="Enter"&&!e.shiftKey&&!e.isComposing){e.preventDefault();submitMessage(input.value.trim());}});
promptButtons.forEach(b=>b.addEventListener("click",()=>submitMessage(b.dataset.prompt)));
reset.addEventListener("click",async()=>{setBusy(true);
  try{await request("/api/reset",{});messages.replaceChildren();welcome.hidden=false;input.value="";status.textContent="New conversation started.";}
  catch(error){status.textContent=error.message;}
  finally{setBusy(false);input.focus();}
});
controlState();
request("/api/session").then(session=>{
  session.messages.forEach(m=>addMessage(m.role,m.content,m.trace||[],m.sources||[]));
  setMode(session.mode);ready=true;controlState();
  status.textContent=session.mode==="demo"?"Demo mode uses local tools and real educational PDFs.":"Ready to learn with Gemini.";
}).catch(error=>{mode.classList.add("failed");mode.textContent="Offline";status.textContent=error.message+" Refresh to reconnect.";});
