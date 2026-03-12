"use client";

import Link from "next/link";
import { FormEvent, useState } from "react";

import { login, signup } from "@/lib/api";


export function AuthForm({ mode }: { mode: "login" | "signup" }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);

    try {
      const response =
        mode === "login"
          ? await login({ email, password })
          : await signup({ email, password, full_name: fullName });

      window.localStorage.setItem("veritext_token", response.access_token);
      window.localStorage.setItem("veritext_email", response.email);
      setMessage(`Authenticated as ${response.email}`);
    } catch (authError) {
      setError(
        authError instanceof Error
          ? authError.message
          : "Authentication failed. Check your credentials and try again."
      );
    }
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="mx-auto max-w-md rounded-[2rem] border border-black/10 bg-white/70 p-8"
    >
      <h1 className="font-display text-4xl text-ink">{mode === "login" ? "Login" : "Create account"}</h1>
      {mode === "signup" ? (
        <input
          className="mt-6 w-full rounded-2xl border border-black/10 bg-white px-4 py-3 outline-none"
          placeholder="Full name"
          value={fullName}
          onChange={(event) => setFullName(event.target.value)}
        />
      ) : null}
      <input
        className="mt-4 w-full rounded-2xl border border-black/10 bg-white px-4 py-3 outline-none"
        type="email"
        placeholder="Email"
        value={email}
        onChange={(event) => setEmail(event.target.value)}
      />
      <input
        className="mt-4 w-full rounded-2xl border border-black/10 bg-white px-4 py-3 outline-none"
        type="password"
        placeholder="Password"
        value={password}
        onChange={(event) => setPassword(event.target.value)}
      />
      <button className="mt-5 w-full rounded-full bg-ink px-5 py-3 text-white">
        {mode === "login" ? "Login" : "Sign up"}
      </button>
      {message ? <p className="mt-4 text-sm text-pine">{message}</p> : null}
      {error ? <p className="mt-4 text-sm text-coral">{error}</p> : null}
      <p className="mt-6 text-sm text-ink/70">
        {mode === "login" ? "Need an account?" : "Already have an account?"}{" "}
        <Link href={mode === "login" ? "/signup" : "/login"} className="text-coral">
          {mode === "login" ? "Sign up" : "Login"}
        </Link>
      </p>
    </form>
  );
}
