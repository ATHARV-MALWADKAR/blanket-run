import { useEffect, useRef } from "react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";

const URGENCY_COLORS = {
  HIGH: "#ef4444",
  MEDIUM: "#f59e0b",
  LOW: "#10b981",
};

export default function MapView({ collectionPoints, shelters }) {
  const mapRef = useRef(null);
  const mapInstanceRef = useRef(null);
  const layerGroupRef = useRef(null);

  useEffect(() => {
    if (!mapInstanceRef.current && mapRef.current) {
      mapInstanceRef.current = L.map(mapRef.current).setView([18.51, 73.85], 12);
      L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: "&copy; OpenStreetMap contributors",
      }).addTo(mapInstanceRef.current);
      layerGroupRef.current = L.layerGroup().addTo(mapInstanceRef.current);
    }

    return () => {
      if (mapInstanceRef.current) {
        mapInstanceRef.current.remove();
        mapInstanceRef.current = null;
      }
    };
  }, []);

  useEffect(() => {
    const group = layerGroupRef.current;
    if (!group) return;
    group.clearLayers();

    collectionPoints.forEach((cp) => {
      L.circleMarker([cp.lat, cp.lng], {
        radius: 10,
        fillColor: "#3b82f6",
        color: "#ffffff",
        weight: 2,
        fillOpacity: 0.9,
      })
        .bindPopup(
          `<strong>${cp.name}</strong><br/>Collection Point<br/>Blankets: ${cp.blankets_available} | Jackets: ${cp.jackets_available}`
        )
        .addTo(group);
    });

    shelters.forEach((sh) => {
      const color = URGENCY_COLORS[sh.urgency] || "#6b7280";
      L.circleMarker([sh.lat, sh.lng], {
        radius: 11,
        fillColor: color,
        color: "#ffffff",
        weight: 2,
        fillOpacity: 0.95,
      })
        .bindPopup(
          `<strong>${sh.name}</strong><br/>Urgency: ${sh.urgency}<br/>Needs: ${sh.blankets_needed} blankets, ${sh.jackets_needed} jackets`
        )
        .addTo(group);
    });
  }, [collectionPoints, shelters]);

  return (
    <div style={{ position: "relative", height: "100%", minHeight: "420px", borderRadius: "12px", overflow: "hidden", border: "1px solid #334155" }}>
      <div ref={mapRef} style={{ width: "100%", height: "100%", minHeight: "420px" }} />
    </div>
  );
}