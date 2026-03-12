"use client";

import { useEffect, useState } from "react";

import { getCurrentUser, type CurrentUser } from "@/lib/api";


export function DashboardSession() {
  const [user, setUser] = useState<CurrentUser | null>(null);

  useEffect(() => {
    async function loadUser() {
      const token = window.localStorage.getItem("veritext_token");
      if (!token) {
        return;
      }

      try {
        const response = await getCurrentUser();
        setUser(response);
      } catch {
        window.localStorage.removeItem("veritext_token");
        window.localStorage.removeItem("veritext_email");
      }
    }

    void loadUser();
  }, []);

  function handleLogout() {
    window.localStorage.removeItem("veritext_token");
    window.localStorage.removeItem("veritext_email");
    setUser(null);
  }

  return (
    <div className="rounded-3xl border border-black/10 bg-white/60 px-5 py-4 text-sm text-ink/80">
      {user ? (
        <div className="flex items-center gap-4">
          <span>{user.email}</span>
          <span>{user.credits} credits</span>
          <button className="text-coral" onClick={handleLogout} type="button">
            Logout
          </button>
        </div>
      ) : (
        <span>Login required for saved scans</span>
      )}
    </div>
  );
}
