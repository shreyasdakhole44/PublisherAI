# PublisherTrust AI 2.0

PublisherTrust AI is a cutting-edge **Editorial Trust Engine** designed for modern publishers. It allows editorial teams to perform a mathematically proven semantic diff across entirely different document formats (e.g., comparing a manuscript DOCX against a typeset PDF), ensuring that no textual corrections are accidentally dropped or altered during the layout and publication process.

## 🌟 Key Features

*   **Semantic Diff Engine:** Unlike basic character-based comparison tools, our engine parses and normalizes structural data, allowing you to directly compare DOCX, PDF, EPUB, and IDML formats. It ignores superficial formatting changes (like pagination or hyphenation) and flags only true textual discrepancies.
*   **MongoDB Atlas Authentication:** Secure login and registration flows backed by MongoDB Atlas. Features encrypted password storage using bcrypt and secure 24-hour JSON Web Token (JWT) sessions.
*   **Premium Modern Interface:** A stunning, highly responsive frontend built with React, Tailwind CSS 4, and Framer Motion. Features mesh gradients, bento-box layouts, and glassmorphic UI elements.
*   **Live Trace Timeline:** Instantly review the entire history of an editorial change. Accept, retain, or revert corrections with a single click.

## 🏗️ Architecture & Tech Stack

The project is structured as a monolithic repository containing two main decoupled components: the FastAPI backend service and the React frontend client.

### Backend (`/ai-service`)
*   **Framework:** FastAPI (Python)
*   **Database:** MongoDB Atlas (accessed asynchronously via `motor`)
*   **Authentication:** JWT (JSON Web Tokens), `passlib`, `bcrypt`
*   **Parsing/Processing:** `python-docx`, `PyMuPDF`, Custom AST Normalizers

### Frontend (`/frontend`)
*   **Framework:** React 18, TypeScript, Vite
*   **Routing:** React Router v6
*   **Styling:** Tailwind CSS 4 (via `@theme` directives and custom mesh-gradient utilities)
*   **Animations:** Framer Motion
*   **Icons:** Lucide-React
*   **State Management:** React Context API (`AuthContext`)

## 📂 Project Structure

```text
PublisherTrust AI/
├── ai-service/                # Backend API service
│   ├── auth.py                # JWT Auth, MongoDB connection, login/register routes
│   ├── database.py            # SQLite schema for Chat/Report storage
│   ├── main.py                # FastAPI entry point & Diff Engine endpoints
│   ├── extractors/            # Format parsers (DOCX, PDF, EPUB, IDML)
│   ├── diff_engine/           # Core semantic comparison algorithms
│   └── normalization/         # Document AST normalization pipeline
│
├── frontend/                  # React User Interface
│   ├── src/
│   │   ├── components/        # Reusable UI components (Cards, Buttons, Badges)
│   │   ├── context/           # Global React Contexts (AuthContext)
│   │   ├── pages/             # Application pages
│   │   │   ├── landing/       # Premium Marketing / Landing Page
│   │   │   ├── auth/          # Login & Registration Page
│   │   │   ├── upload/        # Secure document upload & diff UI
│   │   │   └── DashboardPage/ # User timeline and review queue
│   │   ├── lib/               # Utility functions and API clients
│   │   ├── App.tsx            # Application routing (Protected Routes)
│   │   └── index.css          # Tailwind 4 configurations and mesh gradients
│   └── package.json
└── README.md
```

## 🚀 Setup & Run Instructions

To run this project locally, you will need to start both the backend FastAPI server and the frontend Vite development server.

### 1. Backend Setup (`ai-service`)

Ensure you have Python 3.10+ installed.

```bash
# Navigate to the backend directory
cd ai-service

# (Optional but recommended) Create and activate a virtual environment
python -m venv venv
# Windows: venv\Scripts\activate
# Mac/Linux: source venv/bin/activate

# Install all Python dependencies
pip install -r requirements.txt

# Start the FastAPI development server
uvicorn main:app --reload --port 8000
```
*The backend will run at `http://localhost:8000`. You can access the auto-generated Swagger documentation at `http://localhost:8000/docs`.*

### 2. Frontend Setup (`frontend`)

Ensure you have Node.js 18+ installed.

```bash
# Open a new terminal and navigate to the frontend directory
cd frontend

# Install Node.js dependencies
npm install

# Start the Vite development server
npm run dev
```
*The frontend will run at `http://localhost:5173`. Open this URL in your browser to view the application.*

## 🔒 Environment Variables & Secrets
Currently, the MongoDB Atlas connection string is directly embedded in `ai-service/auth.py`. Before deploying to a production environment, ensure this is moved to a secure `.env` file and parsed using `pydantic-settings` or `os.environ`.

## 🤝 Contributing
1. Create a feature branch (`git checkout -b feature/amazing-feature`)
2. Commit your changes (`git commit -m 'feat: Add amazing feature'`)
3. Push to the branch (`git push origin feature/amazing-feature`)
4. Open a Pull Request
