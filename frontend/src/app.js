const $ = (id) => document.getElementById(id);

function metric(label, value, score, tone) {
  const percent = Math.round(score * 100);
  return `<div class="metric"><span>${label}</span><strong class="${tone}">${value}</strong><div class="bar"><i style="width:${percent}%"></i></div><small>${percent}% confidence</small></div>`;
}

function render(result) {
  const fakeTone = result.fake_news_label === "Fake" ? "danger" : "success";
  const aiTone = result.ai_origin_label === "AI-generated" ? "warning" : "success";
  const items = (result.explanation || []).map((item) => `<li>${item}</li>`).join("");
  const extracted = result.extracted_text ? `<div class="explain"><h3>Extracted Media Text</h3><p>${result.extracted_text}</p><small>${result.extraction_method}</small></div>` : "";
  $("output").className = "";
  $("output").innerHTML = `<div class="metrics">${metric("Fake News", result.fake_news_label, result.fake_news_confidence, fakeTone)}${metric("Origin", result.ai_origin_label, result.ai_origin_confidence, aiTone)}${metric("Risk Score", `${Math.round(result.final_risk_score * 100)}%`, result.final_risk_score, result.final_risk_score >= .5 ? "danger" : "success")}${metric("Sentiment", result.sentiment.label, Math.abs(result.sentiment.score), result.sentiment.label === "Negative" ? "danger" : "success")}</div><div class="explain"><h3>Explanation</h3><ul>${items}</ul></div>${extracted}`;
}

$("analyze").addEventListener("click", async () => {
  const button = $("analyze");
  const file = $("media").files[0];
  const article = $("article").value.trim();
  $("error").hidden = true;
  if (!file && article.length < 20) { $("error").textContent = "Enter at least 20 characters or upload an image/video."; $("error").hidden = false; return; }
  button.disabled = true; button.textContent = "Analyzing...";
  try {
    let response;
    if (file) {
      const form = new FormData(); form.append("file", file); form.append("title", $("title").value); form.append("comments", $("comments").value);
      response = await fetch("/predict-upload", { method: "POST", body: form });
    } else {
      const comments = $("comments").value.split("\n").map((x) => x.trim()).filter(Boolean);
      response = await fetch("/predict", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ title: $("title").value, article, comments }) });
    }
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "The server could not analyze this input.");
    render(data);
  } catch (error) { $("error").textContent = error.message; $("error").hidden = false; }
  finally { button.disabled = false; button.textContent = "Analyze News"; }
});
