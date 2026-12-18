export default function ClaimBoard({ deliveries, collectionPoints, shelters, onClaim, simulateConflict }) {
  const getPointName = (id) => collectionPoints.find((p) => p.point_id === id)?.name || id;
  const getShelter = (id) => shelters.find((s) => s.shelter_id === id);

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "12px" }}>
      {deliveries.map((del) => {
        const shelter = getShelter(del.shelter_id);
        const isClaimed = del.status !== "OPEN";
        return (
          <div
            key={del.delivery_id}
            style={{
              background: "#1e293b",
              border: "1px solid #334155",
              borderRadius: "10px",
              padding: "14px",
              display: "flex",
              flexDirection: "column",
              gap: "8px",
            }}
          >
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <span style={{ fontWeight: 600, color: "#f8fafc" }}>
                {del.qty} {del.item_type}
              </span>
              <span
                style={{
                  fontSize: "12px",
                  padding: "2px 8px",
                  borderRadius: "999px",
                  background: isClaimed ? "#334155" : shelter?.urgency === "HIGH" ? "#7f1d1d" : "#065f46",
                  color: isClaimed ? "#94a3b8" : "#f8fafc",
                }}
              >
                {isClaimed ? del.status : shelter?.urgency || "OPEN"}
              </span>
            </div>

            <div style={{ fontSize: "13px", color: "#cbd5e1" }}>
              <div>From: <strong>{getPointName(del.point_id)}</strong></div>
              <div>To: <strong>{shelter?.name || del.shelter_id}</strong></div>
            </div>

            <button
              onClick={() => onClaim(del.delivery_id)}
              disabled={isClaimed}
              style={{
                marginTop: "4px",
                padding: "8px 12px",
                borderRadius: "8px",
                border: "none",
                cursor: isClaimed ? "not-allowed" : "pointer",
                background: isClaimed ? "#475569" : simulateConflict ? "#d97706" : "#2563eb",
                color: "#ffffff",
                fontWeight: 600,
              }}
            >
              {isClaimed ? "Claimed" : simulateConflict ? "Claim Bundle (Test 409 Conflict)" : "Claim Bundle"}
            </button>
          </div>
        );
      })}
    </div>
  );
}