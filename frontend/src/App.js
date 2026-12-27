import { lazy, Suspense, useEffect, useState } from "react";
import { motion } from "framer-motion";
import { Route, Routes } from "react-router-dom";
import { Toaster } from "sonner";
import { ContentProvider } from "@/content";
import { useLenis } from "@/hooks/useLenis";
import Logo from "@/components/Logo";
import Navbar from "@/components/Navbar";
import Hero from "@/components/Hero";
import Marquee from "@/components/Marquee";
import About from "@/components/About";
import Projects from "@/components/Projects";
import TechStack from "@/components/TechStack";
import AiWorkflows from "@/components/AiWorkflows";
import Services from "@/components/Services";
import Testimonials from "@/components/Testimonials";
import Contact from "@/components/Contact";
import Footer from "@/components/Footer";
import ChatWidget from "@/components/ChatWidget";
import ProjectPage from "@/pages/ProjectPage";
import NotFound from "@/pages/NotFound";
import { API } from "@/lib/backend";

// Visitors never need the admin panel, so it stays out of the main bundle.
const Admin = lazy(() => import("@/pages/Admin"));

function Intro() {
  useEffect(() => {
    sessionStorage.setItem("intro", "1");
  }, []);
  return (
    <motion.div
      className="fixed inset-0 z-[100] grid place-items-center bg-night"
      initial={{ y: 0 }}
      animate={{ y: "-100%" }}
      transition={{ duration: 0.8, ease: [0.76, 0, 0.24, 1], delay: 1.1 }}
      aria-hidden="true"
      data-intro
    >
      <motion.div
        initial={{ opacity: 0, scale: 0.75 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.5, ease: "easeOut" }}
      >
        <Logo size={80} withWordmark={false} />
      </motion.div>
    </motion.div>
  );
}

// Everything around the page content: navbar, footer, chat, theme and visit tracking.
function Layout({ children }) {
  // Prerendered HTML is always dark; the script in index.html has already put the saved
  // theme on <html>, so read it back after hydration.
  const [dark, setDark] = useState(true);
  useLenis();

  useEffect(() => setDark(document.documentElement.classList.contains("dark")), []);

  const toggleTheme = () => {
    const next = !dark;
    document.documentElement.classList.toggle("dark", next);
    localStorage.setItem("theme", next ? "dark" : "light");
    setDark(next);
  };

  useEffect(() => {
    if (sessionStorage.getItem("pv")) return;
    sessionStorage.setItem("pv", "1");
    let sid = localStorage.getItem("pv_sid");
    if (!sid) {
      sid = Math.random().toString(36).slice(2);
      localStorage.setItem("pv_sid", sid);
    }
    fetch(`${API}/track`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ path: window.location.pathname, sid, ref: document.referrer.slice(0, 300) }),
    }).catch(() => {});
  }, []);

  return (
    <div className="relative min-h-screen bg-night font-body text-slate-300">
      <div className="grain pointer-events-none fixed inset-0 z-[90] opacity-[0.04]" aria-hidden="true" />
      <Navbar dark={dark} onToggleTheme={toggleTheme} />
      <main>{children}</main>
      <Footer />
      <ChatWidget />
    </div>
  );
}

function Home() {
  return (
    <Layout>
      <Intro />
      <Hero />
      <Marquee />
      <About />
      <Projects />
      <TechStack />
      <AiWorkflows />
      <Services />
      <Testimonials />
      <Contact />
    </Layout>
  );
}

function useHtmlTheme() {
  const read = () => (document.documentElement.classList.contains("dark") ? "dark" : "light");
  const [theme, setTheme] = useState("dark");
  useEffect(() => {
    setTheme(read());
    const obs = new MutationObserver(() => setTheme(read()));
    obs.observe(document.documentElement, { attributes: true, attributeFilter: ["class"] });
    return () => obs.disconnect();
  }, []);
  return theme;
}

// The router comes from the caller: BrowserRouter in index.js, StaticRouter in prerender-entry.jsx.
export default function App() {
  const theme = useHtmlTheme();
  return (
    <ContentProvider>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/projects/:slug" element={<Layout><ProjectPage /></Layout>} />
        <Route path="/admin" element={<Suspense fallback={null}><Admin /></Suspense>} />
        <Route path="*" element={<Layout><NotFound /></Layout>} />
      </Routes>
      <Toaster theme={theme} position="bottom-right" richColors />
    </ContentProvider>
  );
}
