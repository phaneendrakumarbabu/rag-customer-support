import { cn } from "@/lib/utils";
import { useState } from "react";

export const Component = () => {
  const [count, setCount] = useState(0);

  return (
    <div className={cn("flex flex-col items-center gap-4 p-6 rounded-xl border border-[var(--border)] bg-[var(--card)] shadow-sm")}>
      <h1 className="text-2xl font-bold mb-2 text-[var(--foreground)]">Component Example</h1>
      <h2 className="text-xl font-semibold text-[var(--foreground)] tabular-nums">{count}</h2>
      <div className="flex gap-2">
        <button
          onClick={() => setCount((prev) => prev - 1)}
          className="px-4 py-2 rounded-[var(--radius-md)] bg-[var(--secondary)] text-[var(--secondary-foreground)] hover:bg-[var(--accent)] border border-[var(--border)] text-sm font-medium transition-colors cursor-pointer"
        >
          −
        </button>
        <button
          onClick={() => setCount((prev) => prev + 1)}
          className="px-4 py-2 rounded-[var(--radius-md)] bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-90 text-sm font-medium transition-opacity cursor-pointer"
        >
          +
        </button>
      </div>
    </div>
  );
};

export default Component;
