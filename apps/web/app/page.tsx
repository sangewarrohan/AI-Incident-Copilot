import Link from "next/link";

export default function Landing() {
  return (
    <div className="min-h-screen bg-bg text-text flex flex-col items-center justify-center p-8">
      <div className="max-w-3xl text-center space-y-6">
        <h1 className="text-5xl font-bold tracking-tight">AI Incident Copilot</h1>
        <p className="text-xl text-text-muted">
          Watch your services. Detect anomalies. Group alerts. Find root causes. Chat with your incidents.
        </p>
        <div className="flex gap-4 justify-center">
          <Link href="/login" className="px-6 py-3 bg-accent text-white rounded-md font-medium hover:bg-accent/90">
            Sign in
          </Link>
          <Link href="/dashboard" className="px-6 py-3 border border-border rounded-md font-medium hover:bg-surface-2">
            Dashboard
          </Link>
        </div>
      </div>
    </div>
  );
}
