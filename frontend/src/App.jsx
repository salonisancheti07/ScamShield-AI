import { lazy, Suspense } from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import Analyzer from "./components/Analyzer";
import Home from "./pages/Home";
import Limitations from "./pages/Limitations";

const Performance = lazy(() => import("./pages/Performance"));

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<Home />} />
        <Route
          path="/sms"
          element={
            <Analyzer
              kind="sms"
              title="SMS Analyzer"
              description="Screen an SMS message for scam, spam and impersonation signals."
              placeholder="Example: Your KYC is suspended. Verify immediately..."
            />
          }
        />
        <Route
          path="/whatsapp"
          element={
            <Analyzer
              kind="whatsapp"
              title="WhatsApp Analyzer"
              description="Analyze a copied WhatsApp message using the SMS model."
              placeholder="Paste the WhatsApp text here..."
            />
          }
        />
        <Route
          path="/url"
          element={
            <Analyzer
              kind="url"
              title="URL Scanner"
              description="Inspect lexical URL features without opening or fetching the link."
              placeholder="https://example.com"
              isUrl
            />
          }
        />
        <Route
          path="/performance"
          element={
            <Suspense fallback={<div className="panel pending">Loading evaluation dashboard...</div>}>
              <Performance />
            </Suspense>
          }
        />
        <Route path="/limitations" element={<Limitations />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}
