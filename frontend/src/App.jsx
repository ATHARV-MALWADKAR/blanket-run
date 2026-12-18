import { useEffect, useState } from "react";
import { API_BASE_URL } from "./config";
import { mockDashboard } from "./mockData";
import MapView from "./components/MapView";
import ClaimBoard from "./components/ClaimBoard";

export default function App() {
  const [data, setData] = useState(mockDashboard);
  const [banner, setBanner] = useState(null);
  const [simulateConflict, setSimulateConflict] = useState(false);

  useEffect(() => {
    if (!API_BASE_URL) return;
    fetch(`${API_BASE_URL}/dashboard`)
      .then((res) => res.json())
      .then((json) => setData(json))
      .catch(() => setBanner({ type: "warn", text: "Using offline mock data (API unreachable)." }));
  }, []);

  const handleClaim = async (deliveryId) => {
    if (API_BASE_URL && !simulateConflict) {
      try {
        const res = await fetch(`${API_BASE_URL}/deliveries/${deliveryId}/claim`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ volunteer_id: "VOL-SOHAM" }),
        });
        if (res.status === 409) {
          setBanner({ type: "error", text: "Already claimed by another volunteer — stock protected (409 Conflict)." });
          return;
        }
        if (!res.ok) throw new Error("Claim failed");
      } catch {
        setBanner({ type: "error", text: "Could not reach backend API." });
        return;
      }
    } else if (simulateConflict) {
      setBanner({ type: "error", text: "Already claimed by another volunteer — stock protected (409 Conflict)." });
      return;
    }

    setData((prev) => ({
      ...prev,
      deliveries: prev.deliveries.map((d) =>
        d.delivery_id === deliveryId ? { ...d, status: "CLAIMED" } : d
      ),
    }));
    setBanner({ type: "success", text: `Bundle ${deliveryId} claimed successfully! Stock reserved.` });
  };

  const totalBlankets = data.collection_points.reduce((sum, p) => sum + p.blankets_available, 0);
  const openBundles = data.deliveries.filter((d) => d.status === "OPEN").length;

  return (
    <div style={{ minHeight: "100vh", background: "#0f172a", color: "#f8fafc", fontFamily: "system-ui, sans-serif", padding: "20px" }}>
      <header style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "12px", marginBottom: "16px" }}>
        <div>
          <h1 style={{ margin: 0, fontSize: "24px" }}>Blanket Run</h1>
          <p style={{ margin: "4px 0 0", color: "#94a3b8", fontSize: "14px" }}>
            Real-time winter relief coordination & atomic claim protection
          </p>
        </div>

        <label style={{ display: "flex", alignItems: "center", gap: "8px", fontSize: "13px", color: "#cbd5e1", cursor: "pointer" }}>
          <input
            type="checkbox"
            checked={simulateConflict}
            onChange={(e) => setSimulateConflict(e.target.checked)}
          />
          Simulate 409 Race-Condition Conflict
        </label>
      </header>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(160px, 1fr))", gap: "12px", marginBottom: "16px" }}>
        <div style={{ background: "#1e293b", padding: "12px 16px", borderRadius: "10px", border: "1px solid #334155" }}>
          <div style={{ fontSize: "12px", color: "#94a3b8" }}>Blankets Available</div>
          <div style={{ fontSize: "22px", fontWeight: 700 }}>{totalBlankets}</div>
        </div>
        <div style={{ background: "#1e293b", padding: "12px 16px", borderRadius: "10px", border: "1px solid #334155" }}>
          <div style={{ fontSize: "12px", color: "#94a3b8" }}>Active Shelters</div>
          <div style={{ fontSize: "22px", fontWeight: 700 }}>{data.shelters.length}</div>
        </div>
        <div style={{ background: "#1e293b", padding: "12px 16px", borderRadius: "10px", border: "1px solid #334155" }}>
          <div style={{ fontSize: "12px", color: "#94a3b8" }}>Open Bundles</div>
          <div style={{ fontSize: "22px", fontWeight: 700 }}>{openBundles}</div>
        </div>
      </div>

      {banner && (
        <div
          style={{
            marginBottom: "16px",
            padding: "10px 14px",
            borderRadius: "8px",
            background: banner.type === "error" ? "#7f1d1d" : banner.type === "success" ? "#065f46" : "#78350f",
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
          }}
        >
          <span>{banner.text}</span>
          <button onClick={() => setBanner(null)} style={{ background: "transparent", border: "none", color: "#fff", cursor: "pointer" }}>
            Dismiss
          </button>
        </div>
      )}

      <main style={{ display: "grid", gridTemplateColumns: "2fr 1fr", gap: "16px", alignItems: "start" }}>
        <MapView collectionPoints={data.collection_points} shelters={data.shelters} />
        <ClaimBoard
          deliveries={data.deliveries}
          collectionPoints={data.collection_points}
          shelters={data.shelters}
          onClaim={handleClaim}
          simulateConflict={simulateConflict}
        />
      </main>
    </div>
  );
}