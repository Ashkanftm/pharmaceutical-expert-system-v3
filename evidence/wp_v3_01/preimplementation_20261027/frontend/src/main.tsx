import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import "./styles.css";

function App() {
  return (
    <main className="shell">
      <section className="status-card" aria-labelledby="system-title">
        <p className="eyebrow">System status</p>
        <h1 id="system-title">Pharmaceutical Expert System V3</h1>
        <p className="status"><span aria-hidden="true" /> Foundation ready</p>
        <p className="description">
          The application shell is running. Scientific and clinical recommendation
          capabilities have not been implemented.
        </p>
      </section>
    </main>
  );
}

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
