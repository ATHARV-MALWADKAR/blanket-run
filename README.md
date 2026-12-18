# Blanket Run 🧣

**Turning donated blankets and jackets into coordinated, race-condition-proof winter deliveries.**

Built by **Team Prompters** for **Winter Hacks 2026 (Bharat Builds Tour)** using AWS serverless technologies.

---

## 🌨️ The Problem

During winter cold waves, donation drives often struggle to coordinate available blankets and jackets with shelters that urgently need them.

Without a centralized tracking system:
- Donation inventory becomes difficult to track.
- Some shelters receive more donations than required.
- Other shelters miss critical winter supplies.
- Multiple volunteers may accidentally claim the same delivery.
- Changing shelter requirements can lead to inefficient deliveries.

## 💡 Our Solution

**Blanket Run** is a winter donation coordination platform that connects collection points, shelters, and volunteers through a centralized system.

It helps track available donations, monitor shelter requirements, coordinate volunteer deliveries, and prevent duplicate delivery claims.

## ✨ Key Features

### 1. Collection Point Management
- Track donated blankets and jackets.
- Organize donation inventory across collection points.
- Monitor available supplies.

### 2. Shelter Need Tracking
- Track blanket and jacket requirements.
- Update shelter needs dynamically.
- Support three urgency levels:
  - `LOW`
  - `MEDIUM`
  - `HIGH`

### 3. Atomic Volunteer Claiming
- Volunteers can claim available deliveries.
- Uses DynamoDB conditional updates.
- Prevents multiple volunteers from claiming the same delivery.
- Returns `200 OK` when a claim succeeds.
- Returns `409 Conflict` when another volunteer has already claimed it.

### 4. Delivery Completion
- Volunteers can mark claimed or in-transit deliveries as delivered.
- Uses DynamoDB transactions to update delivery status and shelter requirements together.
- Helps prevent inconsistent delivery records and shelter need counts.

### 5. Dashboard
- Retrieves collection point information.
- Displays shelter requirements.
- Retrieves delivery information.
- Provides a centralized view of donation coordination.

## 🛠️ Technology Stack

### Frontend
- React 19
- Vite
- JavaScript
- Leaflet

### Backend
- Python 3.12
- AWS Lambda
- Boto3
- Amazon API Gateway (HTTP API)

### Database and Infrastructure
- Amazon DynamoDB
- AWS Serverless Application Model (AWS SAM)
- AWS CloudFormation

## ☁️ AWS Architecture

The application follows a serverless architecture.

```text
             React Frontend
                   |
                   v
          Amazon API Gateway
                   |
                   v
             AWS Lambda
                   |
          +--------+--------+
          |        |        |
          v        v        v
     Collection  Shelters  Deliveries
       Points    Table      Table
          |        |        |
          +--------+--------+
           Amazon DynamoDB
```

### AWS Resources

| AWS Resource | Purpose |
|---|---|
| API Gateway HTTP API | Receives frontend API requests |
| AWS Lambda | Executes backend business logic |
| DynamoDB CollectionPointsTable | Stores collection point records |
| DynamoDB SheltersTable | Stores shelter requirements |
| DynamoDB DeliveriesTable | Stores delivery records |
| AWS SAM | Defines and deploys infrastructure |

## 🔌 Backend API Endpoints

The backend currently defines the following endpoints:

| Method | Endpoint | Function |
|---|---|---|
| GET | `/dashboard` | Retrieve dashboard data |
| POST | `/donations` | Create a donation |
| POST | `/shelters/{id}/need` | Update shelter requirements |
| POST | `/deliveries/{id}/claim` | Claim a delivery |
| POST | `/deliveries/{id}/complete` | Complete a delivery |

### Important API Behaviors

**Volunteer Claiming**

The claim operation uses DynamoDB's `ConditionExpression` to ensure that a delivery can only be claimed while its status is `OPEN`.

**Delivery Completion**

The completion operation uses DynamoDB `TransactWriteItems` to update the delivery status and the corresponding shelter need count atomically.

These mechanisms help maintain consistent records during concurrent volunteer activity.

## 📁 Project Structure

```text
blanket-run/
│
├── backend/
│   ├── src/
│   │   ├── claim_delivery.py
│   │   ├── complete_delivery.py
│   │   ├── create_donation.py
│   │   ├── get_dashboard.py
│   │   └── update_need.py
│   │
│   ├── requirements.txt
│   └── template.yaml
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   ├── components/
│   │   │   ├── ClaimBoard.jsx
│   │   │   └── MapView.jsx
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── config.js
│   │   ├── index.css
│   │   ├── main.jsx
│   │   └── mockData.js
│   ├── package.json
│   └── vite.config.js
│
├── scripts/
│   └── seed_data.py
│
├── .gitignore
└── README.md
```

## 🚀 Getting Started

### Prerequisites

Install the following tools:

- Git
- Node.js and npm
- Python 3.12
- AWS CLI
- AWS SAM CLI
- An AWS account for cloud deployment

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd blanket-run
```

### 2. Set Up the Frontend

```bash
cd frontend
npm install
npm run dev
```

Open the local URL displayed by Vite in your browser.

### 3. Build the Frontend

```bash
npm run build
```

To check frontend code:

```bash
npm run lint
```

### 4. Set Up the Backend

Open another terminal from the project root:

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 5. Deploy the AWS Backend

From the backend directory, build the SAM application:

```bash
sam build
```

Configure your AWS credentials and deploy:

```bash
sam deploy --guided
```

Follow the prompts to configure the AWS deployment.

After deployment, retrieve the API endpoint from the CloudFormation stack outputs.

### 6. Configure the Frontend API

The frontend reads its API base URL from the `VITE_API_URL` environment variable.

Create a `.env` file inside the frontend directory:

```env
VITE_API_URL=https://YOUR_API_GATEWAY_URL
```

Restart the frontend development server after updating the configuration.

**Note:** The frontend configuration defaults to mock data when no API URL is configured. Live backend integration requires a deployed and correctly configured API.

## 🔐 Reliability and Concurrency

A major technical feature of Blanket Run is preventing duplicate volunteer claims.

The system uses:

- DynamoDB conditional updates for delivery claiming.
- Conditional status checks before modifying delivery records.
- DynamoDB transactions for coordinated delivery completion and shelter need updates.
- HTTP conflict responses when concurrent operations cannot be applied.

This helps protect inventory accuracy and maintain consistency across delivery operations.

## 👥 Team

**Team Prompters**

Built for **Winter Hacks 2026 – AWS Winter Hacks / Bharat Builds Tour**.

## 🔮 Future Improvements

- Real-time inventory synchronization.
- Volunteer authentication and role-based access.
- Improved location-based delivery coordination.
- Notifications for high-priority shelter requirements.
- Enhanced monitoring and analytics.
- Expanded accessibility and multilingual support.

---

**Blanket Run – Every blanket counts. Every delivery matters. 🧣**
