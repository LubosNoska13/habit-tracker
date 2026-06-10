export default function AccessDenied() {
  return (
    <div className="flex min-h-screen items-center justify-center bg-background px-4">
      <div className="w-full max-w-sm rounded-xl border border-border bg-surface p-8 text-center">
        <div className="mb-2 text-4xl">🚫</div>
        <h1 className="mb-1 text-xl font-semibold">Access denied</h1>
        <p className="mb-8 text-sm text-muted">
          This is a personal habit tracker. Your Google account is not allowed
          to sign in.
        </p>
        <a
          href="/login"
          className="inline-flex min-h-[44px] items-center justify-center rounded-lg border border-border px-4 py-2 text-sm transition-colors hover:bg-surface-hover"
        >
          Back to login
        </a>
      </div>
    </div>
  )
}
