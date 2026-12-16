"use client";

import { FormEvent, useState } from "react";

const numericFields = [
  ["account_length", "Account length", 128],
  ["number_vmail_messages", "Number vmail messages", 25],
  ["total_day_minutes", "Total day minutes", 265.1],
  ["total_day_calls", "Total day calls", 110],
  ["total_day_charge", "Total day charge", 45.07],
  ["total_eve_minutes", "Total eve minutes", 197.4],
  ["total_eve_calls", "Total eve calls", 99],
  ["total_eve_charge", "Total eve charge", 16.78],
  ["total_night_minutes", "Total night minutes", 244.7],
  ["total_night_calls", "Total night calls", 91],
  ["total_night_charge", "Total night charge", 11.01],
  ["total_intl_minutes", "Total intl minutes", 10],
  ["total_intl_calls", "Total intl calls", 3],
  ["total_intl_charge", "Total intl charge", 2.7],
  ["customer_service_calls", "Customer service calls", 1],
] as const;

const initial: Record<string, string> = Object.fromEntries(numericFields.map(([key,, value]) => [key, String(value)]).concat([
  ["international_plan", "No"], ["voice_mail_plan", "Yes"]
]));

type Result = { prediction: string; probability_percent: number; risk: string; threshold: number; model_version: string };

export default function Home() {
  const [values, setValues] = useState(initial);
  const [result, setResult] = useState<Result | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(e: FormEvent) {
    e.preventDefault(); setLoading(true); setError(""); setResult(null);
    const api = (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000").replace(/\/$/, "");
    const payload: Record<string, string | number> = {};
    numericFields.forEach(([key]) => payload[key] = Number(values[key]));
    payload.international_plan = values.international_plan;
    payload.voice_mail_plan = values.voice_mail_plan;
    try {
      const response = await fetch(`${api}/predict`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Prediksi gagal.");
      setResult(data);
    } catch (err) { setError(err instanceof Error ? err.message : "Tidak dapat menghubungi server."); }
    finally { setLoading(false); }
  }

  return <main className="shell">
    <nav className="nav"><div className="brand"><span className="brandIcon">C</span><span>Churn<span className="green">Guard</span></span></div><span className="navTag">MACHINE LEARNING SYSTEM</span></nav>
    <section className="hero"><div><p className="eyebrow">CUSTOMER RETENTION INTELLIGENCE</p><h1>Kenali risiko churn<br/><span className="green">sebelum terlambat.</span></h1><p className="sub">Masukkan informasi pelanggan untuk memperkirakan kemungkinan pelanggan berhenti menggunakan layanan.</p></div><div className="heroStat"><div className="pulse"></div><span>AI PREDICTION</span><strong>MLP Neural Network</strong><small>PyTorch model · Telecom dataset</small></div></section>
    <div className="content">
      <form className="panel" onSubmit={submit}>
        <div className="panelHead"><div><p className="eyebrow">INPUT DATA</p><h2>Informasi pelanggan</h2></div><span className="step">17 FEATURES</span></div>
        <div className="sectionLabel">01 / AKTIVITAS & TAGIHAN</div>
        <div className="fields">{numericFields.map(([key, label]) => <label className="field" key={key}><span>{label}</span><input type="number" step="any" min="0" required value={values[key]} onChange={e=>setValues({...values,[key]:e.target.value})}/></label>)}</div>
        <div className="sectionLabel">02 / LAYANAN PELANGGAN</div>
        <div className="fields two">{[["international_plan","International plan"],["voice_mail_plan","Voice mail plan"]].map(([key,label])=><label className="field" key={key}><span>{label}</span><select value={values[key]} onChange={e=>setValues({...values,[key]:e.target.value})}><option>No</option><option>Yes</option></select></label>)}</div>
        <button className="submit" disabled={loading}>{loading ? "Menganalisis..." : "Jalankan Prediksi"} <span>↗</span></button>
        <p className="fine">Data diproses oleh model MLP PyTorch hasil training Google Colab.</p>
      </form>
      <aside className="side">
        <div className="result panel"><p className="eyebrow">HASIL ANALISIS</p><h2>Prediksi churn</h2>
          {!result && !error && <div className="empty"><div className="emptyIcon">◎</div><strong>Menunggu data</strong><p>Hasil prediksi akan muncul di sini setelah analisis dijalankan.</p></div>}
          {error && <div className="error">{error}</div>}
          {result && <div className="outcome"><div className="risk" data-risk={result.risk}>{result.risk} Risk</div><h3>{result.prediction}</h3><div className="percent">{result.probability_percent}<small>%</small></div><p>Probabilitas churn pelanggan</p><div className="bar"><span style={{width:`${result.probability_percent}%`}}/></div><div className="meta"><span>Threshold model</span><b>{(result.threshold*100).toFixed(0)}%</b></div><div className="meta"><span>Model version</span><b>{result.model_version}</b></div></div>}
        </div>
        <div className="note"><span>✦</span><div><strong>Bagaimana cara kerja?</strong><p>Data pelanggan melalui preprocessing yang sama dengan proses training, lalu dianalisis oleh jaringan saraf MLP.</p></div></div>
      </aside>
    </div>
    <footer><span>CHURNGUARD © 2026</span><span>Customer Churn Prediction · Academic Project</span></footer>
  </main>;
}
