import Link from "next/link";


const navItems = [
  { href: "/", label: "Home" },
  { href: "/pricing", label: "Pricing" },
  { href: "/dashboard", label: "Dashboard" },
  { href: "/classrooms", label: "Classrooms" },
  { href: "/admin", label: "Admin" },
  { href: "/login", label: "Login" }
];


export function SiteHeader() {
  return (
    <header className="border-b border-black/10 bg-white/55 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
        <Link href="/" className="font-display text-2xl font-semibold text-ink">
          VeriText
        </Link>
        <nav className="flex items-center gap-5 text-sm text-ink/80">
          {navItems.map((item) => (
            <Link key={item.href} href={item.href} className="transition hover:text-coral">
              {item.label}
            </Link>
          ))}
        </nav>
      </div>
    </header>
  );
}
