import "./globals.css";
import Navbar from "@/components/Navbar";

export const metadata = {
  title: "AI Freelance Opportunity Discovery & Outreach Agent",
  description: "Identify operational freelance opportunities with evidence-based AI reasoning.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="bg-slate-50 text-slate-900 min-h-screen flex flex-col font-sans">
        <Navbar />
        <main className="flex-1 max-w-7xl w-full mx-auto p-4 sm:p-6 lg:p-8">
          {children}
        </main>
        <footer className="bg-slate-900 text-slate-400 py-6 text-center text-xs border-t border-slate-800">
          <p>© {new Date().getFullYear()} AI Freelance Opportunity Discovery Agent — Local MVP</p>
        </footer>
      </body>
    </html>
  );
}
