const { useMemo, useState } = React;

const API_URL = window.location.protocol.startsWith("http")
  ? window.location.origin
  : "http://127.0.0.1:8000";

const examples = {
  real: {
    title: "Health ministry confirms new vaccination schedule for schools",
    article:
      "According to the official statement released by the Health Ministry, the revised vaccination schedule will begin next month in government and private schools. Public records show that the decision followed recommendations from university researchers and district medical officers. Officials said parents will receive written notices before each session.",
    comments:
      "Verified by the school circular.\nThis looks reliable and helpful.\nGood decision if implemented properly.",
  },
  fake: {
    title: "Breaking shocking secret cure exposed overnight",
    article:
      "BREAKING! A miracle cure has gone viral and they do not want you to know about it. Anonymous sources claim it works instantly with no evidence required. Share this shocking story before it disappears!",
    comments:
      "This looks fake.\nNo official source is given.\nSeems like a scam and misleading rumor.",
  },
  ai: {
    title: "The evolving landscape of digital education",
    article:
      "Digital education plays a crucial role in the modern learning landscape. Furthermore, it is important to note that online platforms provide comprehensive opportunities for students. Moreover, this multifaceted approach can enhance accessibility, flexibility, and engagement. In conclusion, digital education underscores the importance of innovation in academic environments.",
    comments:
      "Sounds generic.\nMaybe AI written.\nNo specific evidence.",
  },
  tamil: {
    title: "அரசு புதிய கல்வி திட்டத்தை அறிவித்துள்ளது",
    article:
      "அரசின் அதிகாரப்பூர்வ அறிக்கையின்படி, புதிய கல்வித் திட்டம் அடுத்த மாதம் முதல் அனைத்து பள்ளிகளிலும் செயல்படுத்தப்படும். பொது பதிவுகள் மற்றும் பல்கலைக்கழக ஆய்வாளர்களின் பரிந்துரைகளின் அடிப்படையில் இந்த முடிவு எடுக்கப்பட்டது. பெற்றோருக்கு முன்கூட்டியே தகவல் வழங்கப்படும்.",
    comments:
      "இது நம்பகமான செய்தி.\nஅதிகாரப்பூர்வ அறிக்கை உள்ளது.\nஇந்த செய்தி நல்லதாக உள்ளது.",
  },
  hindi: {
    title: "सरकार ने नई शिक्षा योजना की घोषणा की",
    article:
      "सरकारी रिपोर्ट और आधिकारिक बयान के अनुसार, नई शिक्षा योजना अगले महीने से सभी स्कूलों में लागू की जाएगी। विश्वविद्यालय के शोधकर्ताओं की सिफारिशों के आधार पर यह निर्णय लिया गया है। अभिभावकों को पहले से सूचना दी जाएगी।",
    comments:
      "यह विश्वसनीय खबर है।\nआधिकारिक बयान दिया गया है।\nयह अच्छा निर्णय है।",
  },
};

function App() {
  const [title, setTitle] = useState(examples.real.title);
  const [article, setArticle] = useState(examples.real.article);
  const [comments, setComments] = useState(examples.real.comments);
  const [mediaFile, setMediaFile] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const commentList = useMemo(
    () => comments.split("\n").map((line) => line.trim()).filter(Boolean),
    [comments],
  );

  async function analyze() {
    setLoading(true);
    setError("");
    setResult(null);

    try {
      let response;
      if (mediaFile) {
        const form = new FormData();
        form.append("file", mediaFile);
        form.append("title", title);
        form.append("comments", comments);
        response = await fetch(`${API_URL}/predict-upload`, { method: "POST", body: form });
      } else {
        response = await fetch(`${API_URL}/predict`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ title, article, comments: commentList }),
        });
      }

      if (!response.ok) {
        const errorBody = await response.json().catch(() => ({}));
        throw new Error(errorBody.detail || "Prediction API returned an error.");
      }

      setResult(await response.json());
    } catch (err) {
      setError(err.message || "Could not reach the backend.");
    } finally {
      setLoading(false);
    }
  }

  function loadExample(key) {
    setTitle(examples[key].title);
    setArticle(examples[key].article);
    setComments(examples[key].comments);
    setMediaFile(null);
    setResult(null);
    setError("");
  }

  return (
    <main className="shell">
      <section className="workspace">
        <header className="topbar">
          <div>
            <p className="eyebrow">Final Year Project</p>
            <h1>Enhanced Fake News Detection</h1>
          </div>
          <div className="model-pill">DeBERTa-v3 + Sentiment + AI-Origin</div>
        </header>

        <div className="layout">
          <section className="panel editor">
            <div className="panel-head">
              <h2>News Input</h2>
              <div className="segmented">
                <button onClick={() => loadExample("real")}>Real</button>
                <button onClick={() => loadExample("fake")}>Fake</button>
                <button onClick={() => loadExample("ai")}>AI</button>
                <button onClick={() => loadExample("tamil")}>Tamil</button>
                <button onClick={() => loadExample("hindi")}>Hindi</button>
              </div>
            </div>

            <label>
              Title
              <input value={title} onChange={(event) => setTitle(event.target.value)} />
            </label>

            <label>
              Article
              <textarea
                className="article-box"
                value={article}
                onChange={(event) => setArticle(event.target.value)}
              />
            </label>

            <label>
              User Comments
              <textarea
                className="comments-box"
                value={comments}
                onChange={(event) => setComments(event.target.value)}
              />
            </label>

            <label>
              Image or Video
              <input
                type="file"
                accept="image/png,image/jpeg,image/webp,image/bmp,image/tiff,video/mp4,video/quicktime,video/x-msvideo,video/x-matroska,video/webm"
                onChange={(event) => setMediaFile(event.target.files?.[0] || null)}
              />
              <small>OCR reads text from images and sampled video frames. You can also keep Article text empty when uploading media.</small>
            </label>

            <button className="primary" onClick={analyze} disabled={loading || (!mediaFile && article.length < 20)}>
              {loading ? "Analyzing..." : "Analyze News"}
            </button>

            {error && <p className="error">{error}</p>}
          </section>

          <section className="panel results">
            <div className="panel-head">
              <h2>Prediction Output</h2>
              <span>{commentList.length} comments</span>
            </div>

            {!result ? (
              <div className="empty-state">
                <strong>Ready for analysis</strong>
                <p>Submit a news article to view fake/real, human/AI, confidence, and sentiment results.</p>
              </div>
            ) : (
              <ResultView result={result} />
            )}
          </section>
        </div>
      </section>
    </main>
  );
}

function ResultView({ result }) {
  return (
    <div className="result-grid">
      <Metric
        label="Fake News"
        value={result.fake_news_label}
        score={result.fake_news_confidence}
        tone={result.fake_news_label === "Fake" ? "danger" : "success"}
      />
      <Metric
        label="Origin"
        value={result.ai_origin_label}
        score={result.ai_origin_confidence}
        tone={result.ai_origin_label === "AI-generated" ? "warning" : "success"}
      />
      <Metric
        label="Risk Score"
        value={`${Math.round(result.final_risk_score * 100)}%`}
        score={result.final_risk_score}
        tone={result.final_risk_score >= 0.5 ? "danger" : "success"}
      />
      <Metric
        label="Sentiment"
        value={result.sentiment.label}
        score={Math.abs(result.sentiment.score)}
        tone={result.sentiment.label === "Negative" ? "danger" : "success"}
      />

      <section className="explain">
        <h3>Explanation</h3>
        <ul>
          {result.explanation.map((item, index) => (
            <li key={index}>{item}</li>
          ))}
        </ul>
      </section>
      {result.extracted_text && (
        <section className="explain extracted">
          <h3>Extracted Media Text</h3>
          <p>{result.extracted_text}</p>
          <small>Processed with {result.extraction_method}.</small>
        </section>
      )}
    </div>
  );
}

function Metric({ label, value, score, tone }) {
  const percentage = Math.round(score * 100);
  return (
    <article className={`metric ${tone}`}>
      <span>{label}</span>
      <strong>{value}</strong>
      <div className="bar" aria-label={`${label} confidence`}>
        <i style={{ width: `${percentage}%` }} />
      </div>
      <small>{percentage}% confidence</small>
    </article>
  );
}

ReactDOM.createRoot(document.getElementById("root")).render(<App />);
