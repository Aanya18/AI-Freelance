import Link from "next/link";

export default function Navbar() {
  return (
    <nav className="bg-slate-900 text-white border-b border-slate-800 sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          <div className="flex items-center space-x-3">
            <span className="bg-blue-600 text-white font-bold p-2 rounded-lg text-lg">AI</span>
            <div>
              <Link href="/" className="font-bold text-lg hover:text-blue-400 transition-colors">
                Freelance LeadFinder
              </Link>
              <p className="text-xs text-slate-400">Opportunity Discovery & Outreach Agent</p>
            </div>
          </div>
          <div className="hidden md:flex space-x-5 text-sm font-medium">
            <Link href="/" className="hover:text-blue-400 transition-colors">Dashboard</Link>
            <Link href="/businesses" className="hover:text-blue-400 transition-colors">Businesses</Link>
            <Link href="/opportunities" className="hover:text-blue-400 transition-colors">Opportunities</Link>
            <Link href="/leads" className="hover:text-blue-400 transition-colors">Leads</Link>
            <Link href="/outreach" className="hover:text-blue-400 transition-colors">Outreach</Link>
            <Link href="/followups" className="hover:text-blue-400 transition-colors">Follow-ups</Link>
            <Link href="/reports" className="hover:text-blue-400 transition-colors">Daily Reports</Link>
            <Link href="/services" className="hover:text-blue-400 transition-colors">Profile & Services</Link>
            <Link href="/settings" className="hover:text-blue-400 transition-colors">Settings</Link>
          </div>
        </div>
      </div>
    </nav>
  );
}
