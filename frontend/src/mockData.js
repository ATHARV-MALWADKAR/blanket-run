export const mockDashboard = {
  collection_points: [
    { point_id: "CP-1", name: "Kothrud Depot", lat: 18.5074, lng: 73.8077, blankets_available: 12, jackets_available: 5 },
    { point_id: "CP-2", name: "Shivajinagar Hub", lat: 18.5308, lng: 73.8475, blankets_available: 8, jackets_available: 10 },
  ],
  shelters: [
    { shelter_id: "SH-1", name: "Deccan Night Shelter", lat: 18.5196, lng: 73.8419, blankets_needed: 10, jackets_needed: 4, urgency: "HIGH" },
    { shelter_id: "SH-2", name: "Kondhwa Shelter", lat: 18.4695, lng: 73.8891, blankets_needed: 5, jackets_needed: 2, urgency: "MEDIUM" },
    { shelter_id: "SH-3", name: "Hadapsar Relief Camp", lat: 18.5089, lng: 73.9259, blankets_needed: 3, jackets_needed: 1, urgency: "LOW" },
  ],
  deliveries: [
    { delivery_id: "DEL-101", point_id: "CP-1", shelter_id: "SH-1", item_type: "blankets", qty: 5, status: "OPEN" },
    { delivery_id: "DEL-102", point_id: "CP-2", shelter_id: "SH-2", item_type: "jackets", qty: 4, status: "OPEN" },
    { delivery_id: "DEL-103", point_id: "CP-2", shelter_id: "SH-1", item_type: "blankets", qty: 5, status: "OPEN" },
  ],
};