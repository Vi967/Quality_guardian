import { Link, useLocation } from "react-router-dom";
import "../styles/Navbar.css";

const Navbar = () => {
  const location = useLocation();

  return (
    <nav className="navbar">
      <div className="container">
        <div className="navbar-content">
          <Link to="/" className="navbar-brand">
            <div className="brand-icon">
              <i className="fas fa-shield-check"></i>
            </div>
            <div className="brand-text">
              <h1>AI Data Quality</h1>
              <p className="brand-subtitle">Guardian</p>
            </div>
          </Link>

          <div className="navbar-nav">
            <NavItem
              to="/"
              icon="fas fa-chart-line"
              label="Dashboard"
              active={location.pathname === "/"}
            />
            <NavItem
              to="/upload"
              icon="fas fa-cloud-upload-alt"
              label="Upload"
              active={location.pathname === "/upload"}
            />
            <NavItem
              to="/history"
              icon="fas fa-history"
              label="History"
              active={location.pathname === "/history"}
            />
          </div>

        </div>
      </div>
    </nav>
  );
};

interface NavItemProps {
  to: string;
  icon: string;
  label: string;
  active: boolean;
}

const NavItem = ({ to, icon, label, active }: NavItemProps) => (
  <Link to={to} className={`nav-item ${active ? "active" : ""}`}>
    <i className={icon}></i>
    <span>{label}</span>
    {active && <div className="nav-indicator"></div>}
  </Link>
);

export default Navbar;
