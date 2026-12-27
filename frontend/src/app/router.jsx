import AdminPage from "../admin/AdminPage.jsx";
import PortfolioPage from "./App.jsx";

export default function AppRouter() {
  const path = window.location.pathname.replace(/\/+$/, "") || "/";
  return path === "/admin" ? <AdminPage /> : <PortfolioPage />;
}
