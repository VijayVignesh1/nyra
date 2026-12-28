import { BookOpen } from "lucide-react";

export function ModelLoadingView() {
return (
<div className="flex h-full min-h-screen flex-col items-center justify-center bg-background px-5">
<div className="mb-5 flex h-16 w-16 items-center justify-center rounded-2xl bg-primary/10">
<BookOpen className="h-8 w-8 text-primary" />
</div>

  <h2 className="text-xl font-semibold tracking-tight">
    Nyra is waking up...
  </h2>

  <p className="mt-2 text-sm text-muted-foreground text-center">
    Loading your AI model. This may take a moment.
  </p>

  <div className="mt-6 h-1.5 w-48 overflow-hidden rounded-full bg-muted">
    <div className="h-full w-1/2 animate-pulse rounded-full bg-primary" />
  </div>
</div>

);
}