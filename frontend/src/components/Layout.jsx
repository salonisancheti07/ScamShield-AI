import { NavLink, Outlet } from "react-router-dom";
import { ShieldCheck } from "lucide-react";

const links = [
  ["Home", "/"],
  ["SMS", "/sms"],
  ["WhatsApp", "/whatsapp"],
  ["URL", "/url"],
  ["Performance", "/performance"],
  ["Model Card", "/limitations"],
];

export default function Layout() {
  return (
    <div className="app-shell">
      <header className="topbar">
        <NavLink className="brand" to="/" aria-label="ScamShield AI home">
          <ShieldCheck size={26} />
          <span>
            <strong>ScamShield</strong>
            <small>AI</small>
          </span>
        </NavLink>
        <nav aria-label="Primary navigation">
          {links.map(([label, href]) => (
            <NavLink
              key={href}
              to={href}
              end={href === "/"}
              className={({ isActive }) => (isActive ? "active" : "")}
            >
              {label}
            </NavLink>
          ))}
        </nav>
      </header>
      <main>
        <Outlet />
      </main>
      <footer>
        <p>Think before you click.</p>
        <p>Screening tool only — never a guarantee of safety.</p>
      </footer>
    </div>
  );
}
