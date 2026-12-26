import { useEffect, useState } from "react";

import {
  LayoutDashboard,
  Route,
  CarFront,
  MapPin,
  Timer,
  History,
  Navigation,
  CloudSun,
  Activity,
  ArrowRight,
  Menu,
  X,
  Map,
  TrafficCone
} from "lucide-react";

import RoutePage from "./components/RoutePage";
import TrafficPage from "./components/TrafficPage";
import HotspotsPage from "./components/HotspotsPage";
import SignalPage from "./components/SignalPage";
import HistoryPage from "./components/HistoryPage";

import { checkBackend } from "./services/api";

import "./App.css";


// ==========================================
// SIDEBAR NAVIGATION
// ==========================================

const navigationItems = [
  {
    id: "dashboard",
    label: "Dashboard",
    icon: LayoutDashboard
  },
  {
    id: "routes",
    label: "Best Route",
    icon: Route
  },
  {
    id: "traffic",
    label: "Live Traffic",
    icon: CarFront
  },
  {
    id: "hotspots",
    label: "Traffic Hotspots",
    icon: MapPin
  },
  {
    id: "signals",
    label: "Signal Optimization",
    icon: Timer
  },
  {
    id: "history",
    label: "History",
    icon: History
  }
];


// ==========================================
// DASHBOARD FEATURES
// ==========================================

const features = [
  {
    id: "routes",
    title: "Best Route Finder",
    description:
      "Find recommended routes using live traffic, travel time and distance.",
    icon: Navigation,
    color: "blue"
  },
  {
    id: "traffic",
    title: "Live Traffic Monitor",
    description:
      "Monitor current congestion, vehicle speed, weather and traffic incidents.",
    icon: CarFront,
    color: "green"
  },
  {
    id: "hotspots",
    title: "Traffic Hotspots",
    description:
      "Explore live and historical congestion across supported Bengaluru roads.",
    icon: MapPin,
    color: "orange"
  },
  {
    id: "signals",
    title: "Signal Optimization",
    description:
      "Optimize simulated traffic signal timings using a Genetic Algorithm.",
    icon: Timer,
    color: "purple"
  }
];


// ==========================================
// DASHBOARD PAGE
// ==========================================

function Dashboard({ onNavigate }) {

  return (
    <div>

      {/* Hero section */}

      <section className="hero">

        <div className="hero-content">

          <div className="hero-label">
            INTELLIGENT URBAN MOBILITY
          </div>

          <h1>
            Smarter roads.
            <br />
            Better journeys.
          </h1>

          <p>
            Explore intelligent route recommendations,
            live traffic conditions and optimized traffic
            signal timings across Bengaluru.
          </p>

          <button
            className="hero-button"
            onClick={() => onNavigate("routes")}
          >

            <Navigation size={19} />

            Find Best Route

            <ArrowRight size={18} />

          </button>

        </div>

        <div className="hero-art">

          <Route size={160} strokeWidth={1.3} />

        </div>

      </section>


      {/* Main features */}

      <div className="section-heading">

        <h2>Traffic management tools</h2>

        <p className="muted">
          Explore the intelligent features of SmartTraffic.
        </p>

      </div>


      <div className="feature-grid">

        {features.map((feature) => {

          const Icon = feature.icon;

          return (

            <button
              key={feature.id}
              className="feature-card"
              onClick={() => onNavigate(feature.id)}
            >

              <div
                className={`feature-icon ${feature.color}`}
              >

                <Icon size={27} />

              </div>

              <h3>{feature.title}</h3>

              <p>{feature.description}</p>

              <div className="feature-link">

                Explore feature

                <ArrowRight size={16} />

              </div>

            </button>

          );

        })}

      </div>


      {/* Connected services */}

      <section className="panel">

        <div className="section-heading">

          <h2>Connected services</h2>

          <p className="muted">
            Technologies powering our traffic management system.
          </p>

        </div>


        <div className="technology-grid">

          <div className="technology-card">

            <Activity
              size={28}
              color="#16a34a"
            />

            <div>

              <h3>Live Traffic</h3>

              <p className="muted">
                TomTom Traffic API
              </p>

            </div>

          </div>


          <div className="technology-card">

            <CloudSun
              size={28}
              color="#2563eb"
            />

            <div>

              <h3>Automatic Weather</h3>

              <p className="muted">
                Open-Meteo Weather API
              </p>

            </div>

          </div>


          <div className="technology-card">

            <Map
              size={28}
              color="#d97706"
            />

            <div>

              <h3>City Coverage</h3>

              <p className="muted">
                Bengaluru, Karnataka
              </p>

            </div>

          </div>

        </div>

      </section>

    </div>
  );
}


// ==========================================
// MAIN APPLICATION
// ==========================================

function App() {

  const [activePage, setActivePage] =
    useState("dashboard");

  const [backendStatus, setBackendStatus] =
    useState("Checking");

  const [sidebarOpen, setSidebarOpen] =
    useState(false);


  // Check backend connection

  useEffect(() => {

    let active = true;

    async function verifyBackend() {

      try {

        const data = await checkBackend();

        if (active) {

          setBackendStatus(
            data.status === "Running"
              ? "Connected"
              : "Offline"
          );

        }

      } catch {

        if (active) {

          setBackendStatus("Offline");

        }

      }

    }

    verifyBackend();

    const interval = setInterval(
      verifyBackend,
      30000
    );

    return () => {

      active = false;

      clearInterval(interval);

    };

  }, []);


  // Handle page navigation

  function navigate(page) {

    setActivePage(page);

    setSidebarOpen(false);

  }


  // Render selected page

  function renderPage() {

    switch (activePage) {

      case "dashboard":

        return (
          <Dashboard onNavigate={navigate} />
        );


      case "routes":

        return <RoutePage />;


      case "traffic":

        return <TrafficPage />;


      case "hotspots":

        return <HotspotsPage />;


      case "signals":

        return <SignalPage />;


      case "history":

        return <HistoryPage />;


      default:

        return (
          <Dashboard onNavigate={navigate} />
        );

    }

  }


  const currentPage = navigationItems.find(
    (item) => item.id === activePage
  );


  return (
    <div className="app-layout">


      {/* Mobile sidebar overlay */}

      {sidebarOpen && (

        <div
          className="sidebar-overlay"
          onClick={() => setSidebarOpen(false)}
        />

      )}


      {/* Sidebar */}

      <aside
        className={`sidebar ${
          sidebarOpen ? "sidebar-open" : ""
        }`}
      >

        <div className="brand">

          <div className="brand-icon">

            <TrafficCone size={27} />

          </div>

          <div>

            <h2>SmartTraffic</h2>

            <p>Urban Mobility System</p>

          </div>


          <button
            className="mobile-close"
            onClick={() => setSidebarOpen(false)}
            aria-label="Close navigation"
          >

            <X size={22} />

          </button>

        </div>


        <div className="navigation-label">

          MAIN MENU

        </div>


        <nav className="navigation">

          {navigationItems.map((item) => {

            const Icon = item.icon;

            return (

              <button
                key={item.id}
                className={`nav-item ${
                  activePage === item.id
                    ? "active"
                    : ""
                }`}
                onClick={() => navigate(item.id)}
              >

                <Icon size={21} />

                <span>{item.label}</span>

              </button>

            );

          })}

        </nav>


        <div className="sidebar-footer">

          <MapPin size={20} />

          <div>

            <strong>Bengaluru</strong>

            <p>Karnataka, India</p>

          </div>

        </div>

      </aside>


      {/* Main content */}

      <main className="main-content">


        {/* Top navigation bar */}

        <header className="topbar">

          <div className="topbar-title">

            <button
              className="mobile-menu"
              onClick={() => setSidebarOpen(true)}
              aria-label="Open navigation"
            >

              <Menu size={25} />

            </button>

            <div>

              <h2>
                {currentPage?.label || "Dashboard"}
              </h2>

              <p className="muted">
                Smart Traffic Optimization
              </p>

            </div>

          </div>


          {/* Backend connection status */}

          <div
            className={`connection-status ${
              backendStatus === "Connected"
                ? "connected"
                : "disconnected"
            }`}
          >

            <span className="status-dot" />

            <span>

              Backend {backendStatus}

            </span>

          </div>

        </header>


        {/* Current page */}

        <div className="page-content">

          {renderPage()}

        </div>


        {/* Footer */}

        <footer className="page-footer">

          Machine Learning-Based Traffic Flow
          Optimization in Smart Cities

        </footer>

      </main>

    </div>
  );

}

export default App;