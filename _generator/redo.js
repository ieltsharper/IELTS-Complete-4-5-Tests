  /* ---- after submitting: the wrong answers can be tried again before the correct ones are shown.
     state.fin.first = the answers as submitted (the score the teacher gets), .tries = the second
     attempts, .solved = put right since, .shown = the student has asked for the correct answers ---- */
  var missed = [], redoBar = null;
  function copy(o){ return JSON.parse(JSON.stringify(o || {})); }
  function idOf(el){ return el.getAttribute("data-id"); }
  function isOpts(el){ return el.classList.contains("opts"); }
  function answerEls(){ return $$(".blk[data-checkable] .gap[data-ans], .blk[data-checkable] .opts[data-ans]"); }
  function current(el){ return isOpts(el) ? state.v[idOf(el)] || "" : el.value; }
  function put(el, v){
    state.v[idOf(el)] = v || "";
    if (isOpts(el)) $$(".opt", el).forEach(function(b){ b.setAttribute("aria-pressed", String(b.getAttribute("data-v") === v)); });
    else el.value = v || "";
  }
  function setFix(el, text, bad){
    var f = el.parentNode.querySelector('.fix[data-for="' + idOf(el) + '"]');
    if (f) { f.textContent = text; f.classList.toggle("miss", bad); }
  }
  function findMissed(){
    missed = answerEls().filter(function(el){ return isOpts(el) ? !$(".opt.right", el) : !el.classList.contains("right"); });
  }
  function markSubmitted(){
    if (state.fin.first) state.v = copy(state.fin.first);
    answerEls().forEach(function(el){ if (!el.hasAttribute("data-locked")) put(el, state.v[idOf(el)]); });
    mark();
    findMissed();
  }
  function stillOpen(){ return missed.filter(function(el){ return !state.fin.solved[idOf(el)]; }); }
  function unlock(el){
    el.classList.remove("right", "wrong");
    if (isOpts(el)) {
      el.removeAttribute("data-frozen");
      $$(".opt", el).forEach(function(b){ b.classList.remove("right", "wrong", "answer"); });
    } else { el.readOnly = false; el.disabled = false; }
    setFix(el, "", false);
  }
  function lockRight(el){
    if (isOpts(el)) {
      el.setAttribute("data-frozen", "1");
      $$(".opt", el).forEach(function(b){
        b.classList.remove("wrong");
        if (b.getAttribute("data-v") === state.v[idOf(el)]) b.classList.add("right");
      });
    } else {
      el.classList.remove("wrong"); el.classList.add("right");
      if (el.tagName === "INPUT") el.readOnly = true; else el.disabled = true;
    }
    setFix(el, "✓", false);
  }
  function goTo(el){
    openSec(el.closest(".sec").id);
    el.scrollIntoView({block: "center"});
  }
  function startRedo(fresh){
    state.fin.redo = true;
    state.fin.tries = state.fin.tries || {};
    state.fin.solved = state.fin.solved || {};
    missed.forEach(function(el){
      put(el, state.fin.tries[idOf(el)]);
      if (state.fin.solved[idOf(el)]) lockRight(el); else unlock(el);
    });
    save(); drawRedo();
    var first = stillOpen()[0];
    if (fresh && first) goTo(first);
  }
  function redoCheck(){
    var used = {};
    /* "choose TWO": a letter already counted cannot be counted again */
    answerEls().forEach(function(el){
      var pair = el.getAttribute("data-pair");
      if (pair && (missed.indexOf(el) < 0 || state.fin.solved[idOf(el)])) used[pair + " " + norm(current(el))] = true;
    });
    stillOpen().forEach(function(el){
      var v = current(el), ok = isRight(el, v), pair = el.getAttribute("data-pair");
      if (ok && pair) { var seen = pair + " " + norm(v); if (used[seen]) ok = false; used[seen] = true; }
      if (ok) { state.fin.solved[idOf(el)] = 1; lockRight(el); return; }
      if (isOpts(el)) $$(".opt", el).forEach(function(b){ b.classList.toggle("wrong", b.getAttribute("data-v") === v); });
      else el.classList.add("wrong");
      setFix(el, v ? "✗ try again" : "✗ not answered", true);
    });
    save(); drawRedo();
  }
  function showKeys(){
    if (!confirm("Show the correct answers? After that you cannot try your wrong answers again.")) return;
    state.fin.shown = true;
    delete state.fin.redo; delete state.fin.tries; delete state.fin.solved;
    markSubmitted();
    save(); drawResult(); drawRedo();
  }
  function drawRedo(){
    var on = !!(state.fin && state.fin.redo && !state.fin.shown);
    document.body.classList.toggle("redoing", on);
    redoBar.hidden = !on;
    if (!on) return;
    var left = stillOpen(), where = {};
    left.forEach(function(el){
      var t = $('.tab[data-sec="' + el.closest(".sec").id + '"]').textContent;
      where[t] = (where[t] || 0) + 1;
    });
    $("#redo-status").textContent = left.length
      ? (missed.length - left.length) + " of " + missed.length + " put right. Still to do: " +
        Object.keys(where).map(function(k){ return k + " (" + where[k] + ")"; }).join(", ")
      : "Well done! You have now put all " + missed.length + " right ✓";
    $("#redo-check").hidden = !left.length;
    $("#redo-show").hidden = !left.length;
  }
  /* the buttons under the score */
  function drawChoices(){
    var hidden = !state.fin.shown, can = hidden && missed.length > 0;
    var again = $("#res-redo");
    again.hidden = !can || !!state.fin.redo;
    again.textContent = "Try the wrong answers again (" + missed.length + ")";
    $("#res-show").hidden = !can;
    $("#res-note").textContent = can
      ? "Your wrong answers are marked ✗. Try them again before you look at the correct answers: your score above does not change."
      : "Scroll down to see what was right and wrong.";
  }
  function redoSetup(){
    redoBar = document.createElement("div");
    redoBar.className = "redobar"; redoBar.hidden = true;
    redoBar.innerHTML = '<span id="redo-status" role="status"></span>' +
      '<button type="button" class="btn primary" id="redo-check">Check</button>' +
      '<button type="button" class="btn" id="redo-show">Show the correct answers</button>';
    document.body.appendChild(redoBar);
    $("#redo-check").addEventListener("click", redoCheck);
    $("#redo-show").addEventListener("click", showKeys);
    $("#res-show").addEventListener("click", showKeys);
    $("#res-redo").addEventListener("click", function(){ startRedo(true); drawResult(); });
    function isOpen(el){ return el && state.fin && state.fin.redo && missed.indexOf(el) >= 0 && !state.fin.solved[idOf(el)]; }
    function noteTry(e){
      var el = e.target.closest ? e.target.closest(".gap[data-ans], .opts[data-ans]") : null;
      if (!isOpen(el) || (e.type === "click" && !e.target.closest(".opt"))) return;
      state.fin.tries[idOf(el)] = current(el);
      if (isOpts(el)) $$(".opt", el).forEach(function(b){ b.classList.remove("wrong"); });
      setFix(el, "", false);
      save();
    }
    ["input", "change", "click"].forEach(function(type){ $("main").addEventListener(type, noteTry); });
    $("main").addEventListener("keydown", function(e){
      if (e.key === "Enter" && e.target.tagName === "INPUT" && isOpen(e.target)) redoCheck();
    });
  }

