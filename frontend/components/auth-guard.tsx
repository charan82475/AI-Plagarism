"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";


export function AuthGuard({
  children,
  redirectTo = "/login",
}: {
  children: React.ReactNode;
  redirectTo?: string;
}) {
  const router = useRouter();
  const [ready, setReady] = useState(false);

  useEffect(() => {
    const token = window.localStorage.getItem("veritext_token");
    if (!token) {
      router.replace(redirectTo);
      return;
    }
    setReady(true);
  }, [redirectTo, router]);

  if (!ready) {
    return (
      <div className="rounded-[2rem] border border-black/10 bg-white/70 p-8 text-sm text-ink/70">
        Checking session...
      </div>
    );
  }

  return <>{children}</>;
}
